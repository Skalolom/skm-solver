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


def pair_failure(line, path, *, initial):
    prefix = f"{path}: "
    stage = "initial solve: " if initial else ""
    require(line.startswith(prefix + stage), line)
    reason = line.removeprefix(prefix + stage)
    kind, _, detail = reason.partition(": ")
    require(reason in ("infeasible", "unbounded", "prototype pivot limit reached")
            or (kind == "numerical failure" and detail.strip()), line)
    return stage + reason


def invoke(binary, *args):
    start = time.perf_counter_ns()
    run = subprocess.run([binary, *args], cwd=ROOT, capture_output=True, text=True)
    elapsed = time.perf_counter_ns() - start
    lines = run.stderr.splitlines()
    require(lines, "missing solver output")
    pair = args[0] == "--reoptimize-mps"
    if run.returncode == 0:
        require(run.stdout, "invalid optimal output")
        status = "optimal"
    else:
        require(run.returncode == 1 and not run.stdout, run.stderr)
        diagnostic = lines.pop()
        if pair:
            # Only an attempted warm solve emits pair metrics.
            status = pair_failure(diagnostic, args[-1], initial=not lines)
            if not lines:
                return status, {"end_to_end_ns": elapsed}, ""
        else:
            status = diagnostic.removeprefix(str(args[-1]) + ": ")
    require(len(lines) == 1, run.stderr)
    data = json.loads(lines[0])
    require(isinstance(data, dict), "invalid solver metrics")
    if pair:
        require(all(isinstance(data.get(stage), dict) for stage in ("initial", "warm"))
                and isinstance(data.get("prices"), list), "invalid reoptimization metrics")
    data["end_to_end_ns"] = elapsed
    return status, data, run.stdout
