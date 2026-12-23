"""Build the Rust solver and read its MPS benchmark CLI output."""
import json
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def build_binary(command):
    # Cargo may use a target triple subdirectory even for native builds.
    messages = subprocess.check_output(command, cwd=ROOT, text=True)
    artifacts = (json.loads(line) for line in messages.splitlines())
    binary, = (Path(msg["executable"]) for msg in artifacts
               if msg["reason"] == "compiler-artifact" and msg["target"]["name"] == "skm-solver"
               and msg["executable"])
    return binary


def invoke(binary, *args):
    start = time.perf_counter_ns()
    run = subprocess.run([binary, *args], cwd=ROOT, capture_output=True, text=True)
    elapsed = time.perf_counter_ns() - start
    metrics, *errors = run.stderr.splitlines()
    data = dict(json.loads(metrics), end_to_end_ns=elapsed)
    if run.returncode == 0:
        require(not errors and run.stdout, "invalid optimal output")
        return "optimal", data, run.stdout
    require(run.returncode == 1 and not run.stdout and len(errors) == 1, run.stderr)
    return errors[0].removeprefix(str(args[-1]) + ": "), data, ""
