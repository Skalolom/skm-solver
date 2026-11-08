#!/usr/bin/env python3
"""Exact supplied-bit references for independent-conditioning-v1; offline only."""
import sys
from fractions import Fraction as Q

FORWARD = Q.from_float(1e-10)
BACKWARD = Q.from_float(1e-12)
EPSILON = Q.from_float(sys.float_info.epsilon)


def classify_gate(accepted, conditions):
    if conditions is None:
        return "NoOrdinaryReference"
    gate = max(conditions) * EPSILON > FORWARD
    return ("MissedGate" if gate else "Agreement") if accepted else (
        "CorrectRejection" if gate else "ConservativeRejection")

import collections
import gzip
import hashlib
import json
import math
import pathlib
import statistics
import time

sys.dont_write_bytecode = True
from evaluate_basis_reliability import solve, vector
from evaluate_sparse_safeguards import fields

ROOT = pathlib.Path(__file__).resolve().parents[1]
VERSION = "independent-conditioning-v1"
DIRECTIONS = ("Normal", "Transpose")
MODES = ("Operational", "Exhaustive")
PATTERNS = ("alternating", "cancellation", "direct", "zero")
COST_FIELDS = ("wall_ns", "total_ns", "condition_ns", "exhaustive_ns", "lu_ns",
               "lu_solve_ns", "original_check_ns", "refinement_ns")


def expected_cases():
    cases = {}
    def add(family, n, p, scale):
        cases[f"{family}-n{n}-p{p}-s{scale}"] = (family, n)
    for n in [3, 5, 8, 12]:
        for p in [-400, 0, 400]: add("hilbert", n, p, 0)
    for n in [4, 6, 8]:
        for p in [0, 4, 8]: add("vandermonde", n, p, 0)
    for n in [4, 8, 12]:
        for p in [14, 18, 20, 22]:
            for scale in [0, 4]: add("near-row", n, p, scale)
    for n in [5, 8, 12]:
        for scale in [0, 8, 9]: add("grcar", n, 3, scale)
    for n in [8, 16, 20]:
        for p in [-400, 0, 400]: add("triangular", n, p, 0)
    for n in [5, 9, 13]:
        for p in [0, 16, 20, 24]:
            for scale in [0, 4]: add("arrowhead", n, p, scale)
    for n in [8, 12]:
        for seed in range(4):
            for level in [0, 17, 18, 19, 20, 50, 51, 52]: add("signed-dense", n, seed*100+level, 0)
    for n in [64, 256]:
        for p in [0, 12]:
            for scale in [0, 8]: add("poisson", n, p, scale)
        for scale in [0, 8]: add("drift", n, 0, scale)
    for family, n in [("singular", 2), ("nonfinite", 2), ("tiny", 1), ("retained", 5)]:
        add(family, n, 0, 0)
    return cases


def norm(v):
    return max(map(abs, v), default=Q(0))


def relative(values, reference):
    return norm([a-b for a, b in zip(values, reference)]) / max(Q(1), norm(reference))


def transpose(entries):
    return {(j, i): a for (i, j), a in entries.items()}


def matvec(entries, values, n):
    result = [Q(0)] * n
    for (i, j), a in entries.items(): result[i] += a * values[j]
    return result


def matrix_norm(entries, n):
    rows = [Q(0)] * n
    for (i, _), a in entries.items(): rows[i] += abs(a)
    return max(rows)


def tridiagonal_solve(entries, rhs):
    """Exact original-bit Thomas elimination, independently checked equations."""
    n = len(rhs)
    diagonal = [entries[i, i] for i in range(n)]
    b = list(rhs)
    for i in range(1, n):
        ratio = entries[i, i-1] / diagonal[i-1]
        diagonal[i] -= ratio * entries[i-1, i]
        b[i] -= ratio * b[i-1]
    answer = [Q(0)] * n
    answer[-1] = b[-1] / diagonal[-1]
    for i in reversed(range(n-1)):
        answer[i] = (b[i] - entries[i, i+1] * answer[i+1]) / diagonal[i]
    assert matvec(entries, answer, n) == rhs, "unreliable tridiagonal reference"
    return answer


class Reference:
    def __init__(self, row):
        self.n = n = int(row["n"])
        self.entries = {}
        self.kind = "ExactRational"
        for item in row["entries"].split(","):
            i, j, bits = item.split(":")
            i, j = int(i), int(j)
            assert 0 <= i < n and 0 <= j < n and (i, j) not in self.entries
            try: value = vector(bits)[0]
            except ValueError:
                self.kind = "NonfiniteInput"
                value = None
            assert value != 0, "explicit zero in emitted sparse input"
            self.entries[i, j] = value
        self.conditions = None
        self.inverse = None
        if self.kind == "NonfiniteInput": return
        self.transposed = transpose(self.entries)
        if row["family"] in ("poisson", "drift"):
            # Positive diagonal, negative adjacent entries, irreducibility,
            # weak row dominance with a strict boundary imply a nonsingular
            # M-matrix; its inverse and inverse transpose are nonnegative.
            assert all(abs(i-j) <= 1 for i, j in self.entries)
            strict = False
            for i in range(n):
                diagonal = self.entries[i, i]
                off = [self.entries[i, j] for j in [i-1, i+1] if 0 <= j < n]
                assert diagonal > 0 and all(a < 0 for a in off)
                assert diagonal >= sum(map(abs, off))
                strict |= diagonal > sum(map(abs, off))
            assert strict
            inverse_norms = [norm(tridiagonal_solve(e, [Q(1)]*n))
                             for e in [self.entries, self.transposed]]
            self.kind = "ExactMMatrixTridiagonal"
        else:
            matrix = [[self.entries.get((i, j), Q(0)) for j in range(n)] for i in range(n)]
            try:
                columns = [solve(matrix, [Q(int(i == j)) for i in range(n)]) for j in range(n)]
            except StopIteration:
                self.kind = "Singular"
                return
            # Check the complete inverse against the supplied original equations.
            for j, column in enumerate(columns):
                assert matvec(self.entries, column, n) == [int(i == j) for i in range(n)]
            self.inverse = [[columns[j][i] for j in range(n)] for i in range(n)]
            inverse_norms = [max(sum(map(abs, r)) for r in self.inverse),
                             max(sum(abs(self.inverse[i][j]) for i in range(n)) for j in range(n))]
        self.conditions = tuple(matrix_norm(e, n)*v for e, v in
                                zip([self.entries, self.transposed], inverse_norms))

    def answer(self, rhs, direction):
        if self.conditions is None: return None
        entries = self.entries if direction == "Normal" else self.transposed
        if self.inverse is None: return tridiagonal_solve(entries, rhs)
        inverse = self.inverse if direction == "Normal" else list(zip(*self.inverse))
        answer = [sum(a*b for a, b in zip(row, rhs)) for row in inverse]
        assert matvec(entries, answer, self.n) == rhs, "unreliable rational reference"
        return answer


def load(path):
    with (gzip.open if str(path).endswith(".gz") else open)(path, "rt") as source:
        return list(source)


def evaluate(lines, output=print, check_sources=True):
    """Validate the complete command output; findings are data, not dropped cases."""
    start = time.perf_counter_ns()
    matrices = {}; events = {}; requests = {}; searches = {}
    metadata = study = summary = resource = None
    for line in lines:
        prefix = line.split(" ", 1)[0]
        if prefix == "METADATA":
            assert metadata is None; metadata = json.loads(line[len(prefix)+1:]); continue
        if prefix == "PROCESS_RESOURCE":
            assert resource is None; resource = json.loads(line[len(prefix)+1:]); continue
        if prefix not in {"MATRIX", "EVENT", "REQUEST", "SEARCH", "SUMMARY", "STUDY"}: continue
        row = fields(line)
        if prefix == "STUDY": assert study is None; study = row
        elif prefix == "SUMMARY": assert summary is None; summary = row
        else:
            if prefix == "MATRIX": target, key = matrices, row["case"]
            else:
                key = (row["case"], row["mode"], int(row["op"]))
                if prefix == "SEARCH": key += (row["direction"],)
                target = {"EVENT": events, "REQUEST": requests, "SEARCH": searches}[prefix]
            assert key not in target, f"duplicate {prefix} record"
            target[key] = row
    assert metadata and study and summary and resource, "missing provenance or summary"
    assert metadata["study"] == study["version"] == summary["study"] == VERSION
    expected_study = dict(policy="multi-start-safeguards-v3", threads="1", precision="f64", starts="4",
                          pairs="4", factor_bound="70", request_bound="77", forward_limit="1e-10",
                          backward_limit="1e-12", corrections="3", cap="8")
    assert all(study[k] == v for k, v in expected_study.items()), "policy changed"
    required = {"Cargo.toml", "Cargo.lock", "src/conditioning_challenge.rs", "src/main.rs",
                "src/simplex/basis_probe/scaling/safeguards.rs", "scripts/run_foundation_benchmark.py",
                "scripts/evaluate_conditioning_challenge.py", "scripts/test_conditioning_challenge.py",
                "docs/benchmarks/independent-conditioning-fixtures-v1.json"}
    required.update(str(p.relative_to(ROOT)) for p in (ROOT/"src").rglob("*.rs"))
    assert required <= metadata["source_sha256"].keys(), "missing source provenance"
    assert len(metadata["binary_sha256"]) == 64
    assert metadata["commands"][2]["exit"] == 0 and len(metadata["commands"][2]["stdout"]) == 40
    if check_sources:
        for relative_path, digest in metadata["source_sha256"].items():
            assert hashlib.sha256((ROOT/relative_path).read_bytes()).hexdigest() == digest, relative_path
    assert resource["exit_code"] == 1 and resource["process_wall_ns"] > 0
    expected = expected_cases()
    assert matrices.keys() == expected.keys(), "incomplete matrix corpus"
    for case, row in matrices.items(): assert (row["family"], int(row["n"])) == expected[case]
    expected_events = {(c, m, op) for c in expected for m in MODES for op in range(9)}
    assert events.keys() == expected_events, "incomplete operation corpus"
    assert requests.keys() == {k for k in expected_events if k[2]}, "incomplete RHS/answer evidence"
    assert searches.keys() == {k+(d,) for k in expected_events for d in DIRECTIONS}, "missing search diagnostics"
    counts = collections.Counter(); gates = collections.Counter(); answers = collections.Counter()
    for mode in MODES:
        for category in ["MissedGate", "CorrectRejection", "ConservativeRejection", "Agreement", "NoOrdinaryReference"]:
            gates[mode, category] = 0
        for category in ["Accurate", "Inaccurate", "NoReturnedAnswer", "NonfiniteInput"]:
            answers[mode, category] = 0
    costs = collections.defaultdict(list); maxima = collections.defaultdict(float)
    references = collections.Counter(); findings = []; offline_ns = 0; max_raw = collections.Counter()
    estimate_ratios = collections.defaultdict(list)
    for case in sorted(expected):
        before = time.perf_counter_ns()
        ref = Reference(matrices[case])
        offline_ns += time.perf_counter_ns()-before
        references[ref.kind] += 1
        if ref.conditions is not None:
            output(f"CONDITION case={case} reference={ref.kind} normal={float(ref.conditions[0]):.12e} transpose={float(ref.conditions[1]):.12e} exact_gate_exceeded={max(ref.conditions)*EPSILON > FORWARD}")
        else: output(f"CONDITION case={case} reference={ref.kind} normal=none transpose=none exact_gate_exceeded=unknown")
        for mode in MODES:
            factor = events[case, mode, 0]
            available = factor["outcome"] == "Accepted"
            category = classify_gate(available, ref.conditions)
            gates[mode, category] += 1
            if category == "MissedGate": findings.append(dict(case=case, mode=mode, finding="MissedGate"))
            if ref.conditions is not None:
                for direction, field, exact in zip(DIRECTIONS, ["condition0", "condition1"], ref.conditions):
                    estimate = float(factor[field])
                    ratio = estimate / float(exact) if math.isfinite(estimate) else None
                    if ratio is not None: estimate_ratios[mode].append(ratio)
                    output(f"ESTIMATE case={case} mode={mode} direction={direction} estimate={estimate:.12e} exact={float(exact):.12e} ratio={ratio}")
            output(f"GATE case={case} mode={mode} outcome={factor['outcome']} category={category} estimate0={factor['condition0']} estimate1={factor['condition1']}")
            for op in range(9):
                key = case, mode, op; r = events[key]
                status = r["outcome"]; n = ref.n
                assert status in {"Accepted", "NumericalFailure", "Unavailable"}
                assert status != "Unavailable" if not op or available else status == "Unavailable"
                assert int(r["corrections"]) <= 3 and int(r["refactors"]) <= (1 if op else 0)
                assert int(r["lu_count"]) <= (1 if not op else int(r["refactors"]))
                bound = (70 if not op else 77) if mode == "Operational" else (2*n+4 if not op else 2*n+11)
                assert 0 <= int(r["raw"]) <= bound, "raw solve work bound exceeded"
                max_raw[mode, "solve" if op else "factor"] = max(max_raw[mode, "solve" if op else "factor"], int(r["raw"]))
                if mode == "Operational": assert r["exhaustive"] == "0", "operational exhaustive probing"
                else: assert 0 <= int(r["exhaustive"]) <= 2*n
                for d in DIRECTIONS:
                    encoded = searches[key+(d,)]["values"]
                    values = [] if not encoded else list(map(float, encoded.split(",")))
                    assert len(values) <= (4 if mode == "Operational" else 0)
                    assert all(math.isfinite(v) and v > 0 for v in values)
                    if mode == "Operational" and not op and available: assert len(values) == 4
                for field in COST_FIELDS: assert int(r[field]) >= 0
                counts[status] += 1
                costs[expected[case][0], mode, "solve" if op else "factor", status].append(r)
                if not op: continue
                request = requests[key]; other = requests[case, MODES[1] if mode == MODES[0] else MODES[0], op]
                assert all(request[k] == other[k] for k in ["pattern", "direction", "rhs", "known"]), "modes received different requests"
                assert request["pattern"] == PATTERNS[(op-1)//2] and request["direction"] == DIRECTIONS[(op-1)%2]
                if ref.kind == "NonfiniteInput":
                    assert request["values"] == "none" and status != "Accepted"
                    answers[mode, "NonfiniteInput"] += 1
                    output(f"ANSWER case={case} mode={mode} op={op} outcome={status} reference=NonfiniteInput accuracy=NoOrdinaryReference")
                    continue
                rhs = vector(request["rhs"]); known = vector(request["known"]); values = vector(request["values"])
                assert len(rhs) == n and (known is None or len(known) == n) and (values is None or len(values) == n)
                assert (known is None) == (request["pattern"] == "direct")
                if known is not None:
                    expected_known = ([Q(0)]*n if request["pattern"] == "zero" else
                        [Q(1) if i % 2 == 0 else -Q(1)+Q(1, 2**20) for i in range(n)]
                        if request["pattern"] == "cancellation" else
                        [Q(2*(i % 7)-5, 2) for i in range(n)])
                    assert known == expected_known, "missing RHS behavior"
                if request["pattern"] == "direct": assert rhs == [int(i == n//2) for i in range(n)]
                if request["pattern"] == "zero": assert rhs == [0]*n
                assert (values is not None) == (status == "Accepted"), "answer/status mismatch"
                before = time.perf_counter_ns()
                reference = ref.answer(rhs, request["direction"])
                offline_ns += time.perf_counter_ns()-before
                supplied = back = generating = generation_error = None
                reference_kind = ref.kind
                if reference is not None:
                    if norm(reference) > Q.from_float(sys.float_info.max): reference_kind = "OutsideF64"
                    if known is not None: generation_error = relative(reference, known)
                if values is not None:
                    assert reference is not None, "accepted answer without nonsingular reference"
                    supplied = relative(values, reference)
                    e = ref.entries if request["direction"] == "Normal" else ref.transposed
                    residual = norm([b-a for a, b in zip(matvec(e, values, n), rhs)])
                    denominator = matrix_norm(e, n)*norm(values)+norm(rhs)
                    back = residual/denominator if denominator else residual
                    accuracy = "Accurate" if supplied <= FORWARD and back <= BACKWARD else "Inaccurate"
                    if known is not None: generating = relative(values, known)
                    maxima["supplied_error"] = max(maxima["supplied_error"], float(supplied))
                    maxima["backward_error"] = max(maxima["backward_error"], float(back))
                    if generating is not None: maxima["known_error"] = max(maxima["known_error"], float(generating))
                    if accuracy == "Inaccurate": findings.append(dict(case=case, mode=mode, op=op, finding=accuracy))
                else: accuracy = "NoReturnedAnswer"
                answers[mode, accuracy] += 1
                answers[mode, "Reference:"+reference_kind] += 1
                def number(v): return "none" if v is None else f"{float(v):.12e}"
                output(f"ANSWER case={case} mode={mode} op={op} outcome={status} reference={reference_kind} accuracy={accuracy} supplied_error={number(supplied)} backward_error={number(back)} known_error={number(generating)} rhs_generation_error={number(generation_error)}")
    assert int(summary["cases"]) == len(expected) and int(summary["events"]) == len(events)
    for field, status in [("accepted", "Accepted"), ("failures", "NumericalFailure"), ("unavailable", "Unavailable")]:
        assert int(summary[field]) == counts[status], "outcome totals disagree"
    for key, samples in sorted(costs.items()):
        metrics = []
        for field in COST_FIELDS:
            v = [int(r[field])/1000 for r in samples]
            metrics.append(f"{field[:-3]}_us={statistics.median(v):.6f}[{min(v):.6f},{max(v):.6f}]")
        output("COST "+" ".join(f"{k}={v}" for k, v in zip(["family", "mode", "kind", "outcome"], key))+f" samples={len(samples)} "+" ".join(metrics))
    result = dict(cases=len(expected), events=len(events), outcomes=dict(counts),
                  gates={":".join(k): v for k, v in sorted(gates.items())},
                  answers={":".join(k): v for k, v in sorted(answers.items())},
                  reference_bases=dict(references), reference_unavailable=0, reference_unreliable=0,
                  maxima=dict(maxima), findings=findings,
                  estimate_ratios={mode: dict(count=len(v), minimum=min(v), maximum=max(v),
                      underestimated=sum(r < 1-1e-8 for r in v)) for mode, v in estimate_ratios.items()},
                  max_raw={":".join(k): v for k, v in sorted(max_raw.items())})
    output("VERIFIED "+json.dumps(result, sort_keys=True))
    output("OFFLINE_COST "+json.dumps(dict(reference_ns=offline_ns, total_evaluator_ns=time.perf_counter_ns()-start), sort_keys=True))
    return result


if __name__ == "__main__":
    assert __debug__, "run without -O; completeness checks require assertions"
    evaluate(load(sys.argv[1]))
