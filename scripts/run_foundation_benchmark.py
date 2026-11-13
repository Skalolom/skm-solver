#!/usr/bin/env python3
"""Retain locked, versioned foundation and lifecycle observations.

Build/metadata commands run before the measured child. On Unix, wait4 records
that child's resource usage, independently of earlier compiler/metadata children.
"""

import datetime
import hashlib
import json
import os
import pathlib
import platform
import subprocess
import sys
import time


ROOT = pathlib.Path(__file__).resolve().parents[1]


def capture(command):
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    return {"command": command, "exit": result.returncode,
            "stdout": result.stdout.strip(), "stderr": result.stderr.strip()}


def main(output, variant="foundation"):
    study, flag = {
        "ordering-equilibration": ("ordering-equilibration-v1", "--basis-ordering-equilibration-probe"),
        "dependency-controlled": ("dependency-controlled-v1", "--basis-dependency-controlled-probe"),
        "connected-signed": ("connected-signed-v1", "--basis-connected-signed-probe"),
        "sparse-signed": ("sparse-signed-v1", "--basis-sparse-signed-probe"),
        "gate": ("planning-gate-v1", "--planning-gate-study"),
        "adopted": ("adopted-lifecycle-v1", "--basis-adopted-lifecycle-probe"),
        "tiny": ("tiny-rhs-v1", "--basis-tiny-rhs-probe"),
        "signed": ("bounded-signed-v1", "--basis-signed-accuracy-probe"),
        "foundation": ("foundation-v3", "--basis-foundation-benchmark"),
        "online": ("online-accuracy-v1", "--basis-online-accuracy-probe"),
        "lifecycle": ("bounded-lifecycle-v1", "--basis-lifecycle-probe"),
        "challenge": ("independent-conditioning-v1", "--basis-conditioning-challenge"),
        "readiness": ("numerical-readiness-v1", "--numerical-readiness-study"),
        "acceptance": ("independent-acceptance-v1", "--basis-acceptance-challenge"),
        "fresh": ("fresh-acceptance-v1", "--basis-fresh-acceptance-probe"),
        "input": ("input-uncertainty-v1", "--basis-input-uncertainty-probe"),
        "witness": ("subnormal-witness-v1", "--basis-witness-probe"),
        "planning": ("planning-readiness-v1", "--planning-readiness-study"),
        "revised": ("revised-lifecycle-v1", "--basis-revised-lifecycle-probe"),
    }[variant]
    output = pathlib.Path(output).resolve()
    build_start = time.perf_counter_ns()
    subprocess.run(["cargo", "build", "--locked", "--release"], cwd=ROOT, check=True)
    build_ns = time.perf_counter_ns() - build_start
    cargo = subprocess.run(["cargo", "metadata", "--locked", "--offline", "--format-version", "1"],
                           cwd=ROOT, check=True, capture_output=True, text=True)
    target = pathlib.Path(json.loads(cargo.stdout)["target_directory"])
    if os.environ.get("CARGO_BUILD_TARGET"):
        target /= os.environ["CARGO_BUILD_TARGET"]
    binary = target / "release" / ("skm-solver.exe" if os.name == "nt" else "skm-solver")
    commands = [["rustc", "--version", "--verbose"], ["cargo", "--version"], ["git", "rev-parse", "HEAD"]]
    if sys.platform == "darwin":
        commands.extend([["sw_vers"], ["sysctl", "-n", "machdep.cpu.brand_string", "hw.ncpu", "hw.memsize"]])
    metadata = {
        "study": study, "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "platform": platform.platform(), "machine": platform.machine(), "python": platform.python_version(),
        "build_command": "cargo build --locked --release", "build_ns": build_ns,
        "release_profile": "Cargo default release profile; see retained manifest and explicit environment",
        "environment": {name: os.environ.get(name) for name in ["RUSTFLAGS", "CARGO_ENCODED_RUSTFLAGS",
                        "CARGO_PROFILE_RELEASE_OPT_LEVEL", "CARGO_PROFILE_RELEASE_LTO",
                        "CARGO_PROFILE_RELEASE_CODEGEN_UNITS", "CARGO_PROFILE_RELEASE_DEBUG",
                        "CARGO_BUILD_TARGET", "CARGO_TARGET_DIR"]},
        "commands": [capture(command) for command in commands],
        "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
    }
    if variant in {"gate", "dependency-controlled", "ordering-equilibration"}:
        metadata["dependency_packages"] = sorted(
            ({key: package[key] for key in ["name", "version", "source"]}
             for package in json.loads(cargo.stdout)["packages"]),
            key=lambda package: (package["name"], package["version"]))
        metadata["numerical_threads"] = 1
        metadata["parallelism"] = "faer::Par::Seq; faer rayon feature disabled"
    sources = sorted(ROOT.joinpath("src").rglob("*.rs")) + [ROOT / name for name in [
        "Cargo.toml", "Cargo.lock", "scripts/run_foundation_benchmark.py",
        "scripts/evaluate_foundation_benchmark.py", "scripts/evaluate_sparse_safeguards.py",
        "scripts/evaluate_basis_reliability.py", "scripts/evaluate_conditioning.py",
        "scripts/evaluate_subnormal.py", "scripts/evaluate_strong_recovery.py", "scripts/evaluate_online_accuracy.py", "scripts/evaluate_lifecycle.py",
        "scripts/evaluate_conditioning_challenge.py", "scripts/test_conditioning_challenge.py"]]
    replay = None
    if variant in {"dependency-controlled", "ordering-equilibration"}:
        replay = pathlib.Path(os.environ["DEPENDENCY_REPLAY"])
        metadata["replay_sha256"] = hashlib.sha256(replay.read_bytes()).hexdigest()
        metadata["retained_archive_sha256"] = hashlib.sha256((ROOT / "docs/benchmarks/connected-signed-v1-2026-11-12.txt.xz").read_bytes()).hexdigest()
        sources.extend(sorted(ROOT.joinpath("scripts").glob("*.py")))
    if variant == "ordering-equilibration":
        metadata["proof_contract"] = dict(policy="ordered-equilibrated-energy-v1",
            union="combined-comparison-rounded-energy-ordered-v1", proposals=2,
            numerical_attempts_added=0, scaling="exact-power-two-two-pass", operational=False)
    if variant == "connected-signed":
        sources.extend(ROOT / name for name in ["scripts/evaluate_connected_signed.py", "scripts/test_connected_signed.py", "scripts/evaluate_declined_references.py", "docs/benchmarks/connected-signed-fixtures-v1.json"])
        sources.extend(ROOT / ("scripts/"+name) for name in ["evaluate_revised_lifecycle.py", "evaluate_adopted_lifecycle.py", "evaluate_acceptance_challenge.py", "evaluate_fresh_acceptance.py", "evaluate_tiny_rhs.py", "evaluate_readiness.py"])
    if variant == "sparse-signed":
        sources.extend(ROOT / name for name in ["scripts/evaluate_sparse_signed.py", "scripts/test_sparse_signed.py", "scripts/evaluate_declined_references.py", "docs/benchmarks/sparse-signed-fixtures-v1.json"])
        sources.extend(ROOT / ("scripts/"+name) for name in ["evaluate_revised_lifecycle.py", "evaluate_adopted_lifecycle.py", "evaluate_acceptance_challenge.py", "evaluate_fresh_acceptance.py", "evaluate_tiny_rhs.py", "evaluate_readiness.py"])
    if variant == "gate":
        sources.extend(ROOT / name for name in [
            "scripts/evaluate_planning_gate.py", "scripts/test_planning_gate.py",
            "scripts/evaluate_adopted_lifecycle.py", "scripts/evaluate_tiny_rhs.py",
            "scripts/evaluate_planning_readiness.py", "scripts/evaluate_declined_references.py",
            "scripts/collect_declined_requests.py", "scripts/evaluate_revised_lifecycle.py",
            "scripts/test_revised_lifecycle.py", "scripts/evaluate_readiness.py",
            "docs/benchmarks/revised-lifecycle-fixtures-v1.json",
            "docs/benchmarks/planning-gate-fixtures-v1.json"])
    if variant == "adopted":
        sources.extend(ROOT / name for name in ["scripts/evaluate_adopted_lifecycle.py", "scripts/test_adopted_lifecycle.py", "scripts/evaluate_tiny_rhs.py", "scripts/evaluate_revised_lifecycle.py", "scripts/test_revised_lifecycle.py", "scripts/evaluate_readiness.py", "docs/benchmarks/revised-lifecycle-fixtures-v1.json", "docs/benchmarks/adopted-lifecycle-fixtures-v1.json"])
    if variant == "tiny":
        sources.extend(ROOT / name for name in ["scripts/evaluate_tiny_rhs.py", "scripts/test_tiny_rhs.py", "scripts/evaluate_revised_lifecycle.py", "scripts/evaluate_readiness.py", "docs/benchmarks/tiny-rhs-fixtures-v1.json"])
    if variant == "challenge":
        sources.append(ROOT / "docs/benchmarks/independent-conditioning-fixtures-v1.json")
    if variant == "readiness":
        sources.extend(ROOT / name for name in ["scripts/evaluate_readiness.py", "scripts/test_readiness.py", "docs/benchmarks/independent-conditioning-fixtures-v1.json"])
    if variant == "acceptance":
        sources.extend(ROOT / name for name in ["scripts/evaluate_acceptance_challenge.py", "scripts/test_acceptance_challenge.py", "scripts/evaluate_fresh_acceptance.py", "scripts/test_fresh_acceptance.py", "docs/benchmarks/fresh-acceptance-fixtures-v1.json", "docs/benchmarks/acceptance-challenge-fixtures-v1.json", "docs/benchmarks/independent-conditioning-fixtures-v1.json"])
    if variant == "signed":
        sources.extend(ROOT / name for name in ["scripts/evaluate_signed_accuracy.py", "scripts/test_signed_accuracy.py", "scripts/evaluate_fresh_acceptance.py", "scripts/test_fresh_acceptance.py", "scripts/evaluate_acceptance_challenge.py", "docs/benchmarks/signed-accuracy-fixtures-v1.json", "docs/benchmarks/fresh-acceptance-fixtures-v1.json", "docs/benchmarks/acceptance-challenge-fixtures-v1.json", "docs/benchmarks/planning-readiness-fixtures-v1.json"])
    if variant == "fresh":
        sources.extend(ROOT / name for name in ["scripts/evaluate_fresh_acceptance.py", "scripts/test_fresh_acceptance.py", "docs/benchmarks/fresh-acceptance-fixtures-v1.json"])
    if variant == "input":
        sources.extend(ROOT / name for name in ["scripts/evaluate_input_uncertainty.py", "scripts/test_input_uncertainty.py", "docs/benchmarks/input-uncertainty-fixtures-v1.json"])
    if variant == "witness":
        sources.extend(ROOT / name for name in ["scripts/evaluate_witness.py", "scripts/test_witness.py", "scripts/evaluate_readiness.py", "docs/benchmarks/subnormal-witness-fixtures-v1.json"])
    if variant == "planning":
        sources.extend(ROOT / name for name in ["scripts/evaluate_planning_readiness.py", "scripts/test_planning_readiness.py", "scripts/evaluate_revised_lifecycle.py", "scripts/test_revised_lifecycle.py", "scripts/evaluate_readiness.py", "scripts/evaluate_acceptance_challenge.py", "scripts/evaluate_fresh_acceptance.py", "scripts/test_fresh_acceptance.py", "docs/benchmarks/revised-lifecycle-fixtures-v1.json", "docs/benchmarks/fresh-acceptance-fixtures-v1.json", "docs/benchmarks/acceptance-challenge-fixtures-v1.json", "docs/benchmarks/planning-readiness-fixtures-v1.json"])
    if variant == "revised":
        sources.extend(ROOT / name for name in ["scripts/evaluate_revised_lifecycle.py", "scripts/test_revised_lifecycle.py", "scripts/evaluate_readiness.py", "docs/benchmarks/revised-lifecycle-fixtures-v1.json", "docs/benchmarks/fresh-acceptance-fixtures-v1.json", "docs/benchmarks/input-uncertainty-fixtures-v1.json", "docs/benchmarks/subnormal-witness-fixtures-v1.json"])
    metadata["source_sha256"] = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources}
    output.parent.mkdir(parents=True, exist_ok=True)
    progress = output.with_suffix(output.suffix + ".stderr")
    print(f"Running {study}; raw={output}; progress={progress}", flush=True)
    with output.open("w") as log, progress.open("w") as errors:
        print("METADATA " + json.dumps(metadata, sort_keys=True), file=log)
        if sys.platform == "darwin":
            print("HOST_MEMORY_BEFORE " + json.dumps(capture(["vm_stat"]), sort_keys=True), file=log)
        log.flush()
        start = time.perf_counter_ns()
        with (replay.open("r") if replay else open(os.devnull)) as input_file:
            process = subprocess.Popen([str(binary), flag], cwd=ROOT,
                                       stdin=input_file, stdout=log, stderr=errors)
        if hasattr(os, "wait4"):
            _, status, usage = os.wait4(process.pid, 0)
            process.returncode = os.waitstatus_to_exitcode(status)
            rss = usage.ru_maxrss
            unit = "bytes" if sys.platform == "darwin" else "KiB" if sys.platform.startswith("linux") else "platform-dependent"
            peak = int(rss) if unit == "bytes" else int(rss * 1024) if unit == "KiB" else None
            resource = {"source": "wait4 exact benchmark child", "ru_maxrss": rss, "ru_maxrss_unit": unit,
                        "peak_rss_bytes": peak, "user_seconds": usage.ru_utime, "system_seconds": usage.ru_stime,
                        "minor_faults": usage.ru_minflt, "major_faults": usage.ru_majflt}
        else:
            process.wait()
            resource = {"source": "unavailable", "peak_rss_bytes": None}
        resource.update({"process_wall_ns": time.perf_counter_ns() - start, "exit_code": process.returncode})
        print("PROCESS_RESOURCE " + json.dumps(resource, sort_keys=True), file=log)
        if sys.platform == "darwin":
            print("HOST_MEMORY_AFTER " + json.dumps(capture(["vm_stat"]), sort_keys=True), file=log)
    print("Retained process observation:", json.dumps(resource, sort_keys=True))
    if process.returncode not in (0, 1):
        raise SystemExit(process.returncode)
    raise SystemExit(process.returncode)


if __name__ == "__main__":
    options = {"--planning-gate": "gate", "--adopted-lifecycle": "adopted", "--tiny-rhs": "tiny", "--signed-accuracy": "signed", "--planning-readiness": "planning", "--acceptance-challenge": "acceptance", "--online-accuracy": "online", "--lifecycle": "lifecycle", "--conditioning-challenge": "challenge", "--readiness": "readiness", "--fresh-acceptance": "fresh", "--input-uncertainty": "input", "--witness": "witness", "--revised-lifecycle": "revised"}
    options["--connected-signed"] = "connected-signed"
    options["--sparse-signed"] = "sparse-signed"
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] not in options):
        raise SystemExit("usage: run_foundation_benchmark.py OUTPUT [--planning-gate|--adopted-lifecycle|--tiny-rhs|--signed-accuracy|--planning-readiness|--acceptance-challenge|--online-accuracy|--lifecycle|--conditioning-challenge|--readiness|--fresh-acceptance|--input-uncertainty|--witness|--revised-lifecycle]")
    main(sys.argv[1], options[sys.argv[2]] if len(sys.argv) == 3 else "foundation")
