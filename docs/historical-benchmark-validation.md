# Validate archived benchmark evidence

Use a full Git checkout on macOS or Linux with Git on PATH and Python 3.11
or newer with the `resource` and `lzma` modules. Preserve the tracked bytes
of local evidence, including Markdown line endings. On a machine configured
for CRLF conversion, clone with `git clone -c core.autocrlf=false <repository-url>`.
From the repository root, run

```sh
(
  cd scripts &&
  python3 -B -m unittest -v test_historical_evidence test_ordering_equilibration \
    test_frozen_policy_challenge test_signed_sparse_action
)
```

These 22 tests use the current Python validators to check archived inputs,
transcripts, proofs and provenance. The signed sparse action checks include
the 129-row examples, all 2,998 supplied inputs and the 206 retained declines.
They also check both compressed and decoded capture digests, the recorded
metadata, each result's input identity and the published summary.
They do not build the Rust solver, establish current solver accuracy or
reproduce historical timings. The signed study recorder's `--verify` option
separately requires a matching recorder and runtime.

## Which sources are checked

| Evidence | Git snapshot | Reason |
| --- | --- | --- |
| Ordering and equilibration, frozen policy handoff | `0a84e8156aedbd00d2004c105dea07fd1d2a15ef` | The original capture recorded HEAD `4b7afbd` before the ordering changes were committed. The publication commit matches all 96 recorded source digests and is the handoff's review base. |
| Signed sparse action inputs | `96991cce31cca5c2f54430e7bf2ac57d06a57add` | The planning reassessment's review base matches all 105 recorded source digests, including those repeated in its predecessor inventory. |
| Signed sparse action results | `f1da87dcb9eb96daaac4c85098f65c149cfa8d73` | The publication commit matches all four Python sources recorded by the study. |

The [source check](../scripts/historical_evidence.py) reads raw Git blobs
for every source listed in each pinned inventory, using a single revision
per inventory. It checks each SHA-256 digest in memory. It never switches
branches or runs code from the snapshot. The policy comparison uses these
same verified bytes. Captures, manifests, prior publications and supporting
documents are read from the checkout, so a missing or altered local artifact
still fails validation.

If Git cannot read a revision, use a full clone or run `git fetch --unshallow`
in a shallow clone with its remote available. For a digest mismatch, inspect
the named file or Git object against the recorded digest. Preserve the
original inventory and capture. Run Python without `-O` so all assertions
are active.

For repository-wide discovery, install the project's Rust toolchain and
dependencies and run `python3 -B -m unittest discover -s scripts -v` from
the root. Some unrelated tests require separately supplied evidence. Report
skips separately from failures and setup errors.
