# planning-gate-v1 complete raw observations

The manifest orders chunks of one single-threaded XZ stream. It records every
compressed chunk's size and SHA-256, and the complete decoded stream's size and
SHA-256. Chunks are not separate XZ files. The decoded stream preserves metadata,
warm-ups, measurements, trial/case order, actual basis columns and RHS bits,
returned answers, failed work, diagnostic candidates, storage and child resources.

From a checkout matching the captured source hashes:

```sh
python3 -B scripts/evaluate_planning_gate.py docs/benchmarks/planning-gate-v1-2026-11-12 > /tmp/gate-reference.txt
```

Generate a new observation, validate it, and package it without replacing this
historical bundle:

```sh
python3 -B scripts/run_foundation_benchmark.py /tmp/gate.txt --planning-gate
python3 -B scripts/evaluate_planning_gate.py /tmp/gate.txt > /tmp/gate-reference.txt
python3 -B scripts/package_planning_capture.py /tmp/gate.txt /tmp/gate-raw
```

The recorder's zero exit means completion, including expected numerical failures;
the evaluator's zero exit validates the evidence. Assertions must be enabled.
The fixture is a frozen actual-input/decision inventory. `--freeze` is an explicit
offline maintenance operation, never part of ordinary reproduction or acceptance.
Reference work and XZ packaging occur after the measured numerical child.
