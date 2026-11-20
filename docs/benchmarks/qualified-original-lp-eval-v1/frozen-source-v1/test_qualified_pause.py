"""Synthetic wrapper cancellation, not numerical or application evidence."""
import json
import os
import pathlib
import signal
import subprocess
import sys
import tempfile
import unittest


class PauseTests(unittest.TestCase):
    def test_interrupt_preserves_partial_capture_and_stops_worker(self):
        base = pathlib.Path(__file__).resolve().parents[1]/'docs/benchmarks/qualified-original-lp-eval-v1'
        prefix = pathlib.Path(tempfile.mkdtemp(prefix='pause-synthetic-', dir=base/'development'))/'worker'
        command = [sys.executable, 'scripts/capture_qualified_work.py', str(prefix), '--seconds', '20',
                   '--', sys.executable, '-u', '-c',
                   'import time; print("partial checkpoint", flush=True); time.sleep(15)']
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        assert process.stdout is not None
        announcement = json.loads(process.stdout.readline())
        # Observe actual worker output before interruption; no guessed delay.
        import time
        deadline = time.monotonic()+5
        while not pathlib.Path(str(prefix)+'.stdout').read_bytes():
            if time.monotonic() >= deadline:
                process.terminate()
                self.fail('worker never reached its partial checkpoint')
            time.sleep(.01)
        process.send_signal(signal.SIGTERM)
        stdout, stderr = process.communicate(timeout=5)
        self.assertEqual(process.returncode, 130, (stdout, stderr))
        receipt = json.loads(pathlib.Path(str(prefix)+'.receipt.json').read_text())
        self.assertIn('SIGTERM', receipt['interrupted'])
        self.assertIn(b'partial checkpoint', pathlib.Path(str(prefix)+'.stdout').read_bytes())
        with self.assertRaises(ProcessLookupError):
            os.kill(announcement['child_pid'], 0)


if __name__ == '__main__':
    unittest.main()
