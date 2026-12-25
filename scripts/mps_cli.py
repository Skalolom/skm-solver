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
    lines = run.stderr.splitlines()
    require(lines, "missing solver output")
    metrics, *errors = lines
    prefix = str(args[-1]) + ": "
    # The pair command emits metrics only after attempting the warm solve.
    # An initial failure has a single diagnostic on stderr instead.
    if args[0] == "--reoptimize-mps" and run.returncode == 1 and not errors:
        initial = prefix + "initial solve: "
        require(not run.stdout and metrics.startswith(initial), run.stderr)
        reason = metrics.removeprefix(initial)
        kind, _, detail = reason.partition(": ")
        require(reason in ("infeasible", "unbounded", "prototype pivot limit reached")
                or (kind == "numerical failure" and detail.strip()), run.stderr)
        return metrics.removeprefix(prefix), {"end_to_end_ns": elapsed}, ""
    data = json.loads(metrics)
    require(isinstance(data, dict), "invalid solver metrics")
    if args[0] == "--reoptimize-mps":
        require({"initial", "warm", "prices"} <= data.keys(), "missing reoptimization metrics")
    data["end_to_end_ns"] = elapsed
    if run.returncode == 0:
        require(not errors and run.stdout, "invalid optimal output")
        return "optimal", data, run.stdout
    require(run.returncode == 1 and not run.stdout and len(errors) == 1
            and errors[0].startswith(prefix), run.stderr)
    return errors[0].removeprefix(prefix), data, ""
