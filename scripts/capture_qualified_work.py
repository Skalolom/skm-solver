#!/usr/bin/env python3
"""Capture one admitted research command; relay interruption to its process group."""
import argparse
import json
import os
import pathlib
import resource
import signal
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prefix', type=pathlib.Path)
    parser.add_argument('--investigation', type=pathlib.Path, required=True,
                        help='explicit investigation store with one live administrative admission')
    parser.add_argument('--seconds', type=float, default=580)
    split = sys.argv.index('--') if '--' in sys.argv else len(sys.argv)
    args = parser.parse_args(sys.argv[1:split])
    command = sys.argv[split+1:]
    if not command or not 0 < args.seconds <= 890:
        parser.error('command and finite admitted timeout required')
    prefix = args.prefix
    investigation = args.investigation.resolve()
    controller = pathlib.Path(__file__).with_name('investigation_control.py')

    def admitted():
        observation = subprocess.run([sys.executable, str(controller), 'status',
                                      str(investigation)], capture_output=True,
                                     text=True, timeout=5, check=True)
        state = json.loads(observation.stdout)
        pending = [v for v in state['attempts'] if v['state'] == 'reserved']
        if state['closed'] is not None or state['stopped'] is not None or len(pending) != 1:
            raise RuntimeError('no unique live administrative admission')
        return dict(pending[0], investigation_identity=state['identity'])

    admission = admitted()
    duration = min(args.seconds, admission['deadline']-time.time(),
                   admission['deadline_monotonic']-time.monotonic())-1
    if duration <= 0:
        raise RuntimeError('no time for admitted command and completion receipt')
    prefix.parent.mkdir(parents=True, exist_ok=True)
    stopped = []
    child = None

    def interrupt(signum, _frame):
        stopped.append(signal.Signals(signum).name)
        if child is not None:
            try:
                os.killpg(child.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    for signum in (signal.SIGINT, signal.SIGTERM):
        signal.signal(signum, interrupt)
    start, wall_start = time.monotonic(), time.time()
    peak_rss_kib = 0
    reason = None
    with open(str(prefix)+'.stdout', 'xb') as stdout, open(str(prefix)+'.stderr', 'xb') as stderr:
        code = 127
        try:
            environment = os.environ.copy()
            environment['QUALIFIED_EVAL_JOURNAL'] = str(investigation/'invocations.jsonl')
            child = subprocess.Popen(command, stdout=stdout, stderr=stderr, start_new_session=True,
                                     env=environment)
            print(json.dumps(dict(child_pid=child.pid, wrapper_pid=os.getpid(), command=command)), flush=True)
            while child.poll() is None:
                if time.monotonic()-start >= duration:
                    reason = 'timeout'
                    interrupt(signal.SIGTERM, None)
                if int((time.monotonic()-start)*10) % 10 == 0:
                    try:
                        if admitted()['ordinal'] != admission['ordinal']:
                            raise RuntimeError('administrative admission changed')
                    except (RuntimeError, subprocess.SubprocessError) as error:
                        reason = str(error)
                        interrupt(signal.SIGTERM, None)
                observation = subprocess.run(['ps', '-o', 'rss=', '-p', str(child.pid)],
                                             capture_output=True, text=True, timeout=2)
                if observation.stdout.strip().isdigit():
                    peak_rss_kib = max(peak_rss_kib, int(observation.stdout.strip()))
                if peak_rss_kib >= 1024*1024:
                    reason = 'sampled-rss-stop'
                    interrupt(signal.SIGTERM, None)
                if stdout.tell()+stderr.tell() > 128*1024**2:
                    reason = 'sampled-output-stop'
                    interrupt(signal.SIGTERM, None)
                time.sleep(.1)
            code = child.wait()
        except (OSError, subprocess.SubprocessError) as error:
            reason = repr(error)
            stderr.write((reason+'\n').encode())
        finally:
            if child is not None:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    receipt = dict(command=command, start=wall_start, elapsed_seconds=time.monotonic()-start,
                   investigation_identity=admission['investigation_identity'],
                   admission_ordinal=admission['ordinal'], effective_seconds=duration,
                   returncode=code, interrupted=stopped, stop_reason=reason,
                   sampled_direct_child_rss_kib=peak_rss_kib,
                   completed_children_cpu_user_seconds=usage.ru_utime,
                   completed_children_cpu_system_seconds=usage.ru_stime,
                   children_high_water_native_units=usage.ru_maxrss,
                   simultaneous_tree_rss='Unavailable', hard_memory_bound='Unavailable',
                   stdout_bytes=os.path.getsize(str(prefix)+'.stdout'),
                   stderr_bytes=os.path.getsize(str(prefix)+'.stderr'))
    with open(str(prefix)+'.receipt.json', 'x') as output:
        json.dump(receipt, output, indent=2)
        output.write('\n')
    print(json.dumps(receipt), flush=True)
    raise SystemExit(130 if stopped else code)


if __name__ == '__main__':
    main()
