#!/usr/bin/env python3
"""Six single-shot offline reference invocations; never an owned LP constructor.

Run with system Python as supervisor. Each worker uses the isolated Python 3.9
environment. No fallback, second solve or auxiliary feasibility/ray solve.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/benchmarks/application-evidence-v1'
PYTHON = '/private/tmp/skm-ticket74-reference-env/bin/python'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True)+'\n')


def number(value):
    return float(value).hex()


def highs(name, rec):
    import highspy
    h = highspy.Highs()
    settings = dict(presolve='off', solver='simplex', threads=1, random_seed=0,
                    time_limit=10.0, simplex_iteration_limit=10000,
                    primal_feasibility_tolerance=1e-7, dual_feasibility_tolerance=1e-7)
    for key, value in settings.items():
        assert h.setOptionValue(key, value) == highspy.HighsStatus.kOk
    assert h.readModel(str(OUT / f'{name}.mps')) == highspy.HighsStatus.kOk
    lp = h.getLp()
    assert lp.col_names_ == rec['column_names'] and lp.row_names_ == rec['row_names']
    model = rec['model']
    matrix = lp.a_matrix_
    assert matrix.format_ == highspy.MatrixFormat.kColwise
    rows = [[] for _ in model['rows']]
    for j in range(lp.num_col_):
        for k in range(matrix.start_[j], matrix.start_[j+1]):
            rows[matrix.index_[k]].append([j, number(matrix.value_[k])])
    assert rows == [r['a'] for r in model['rows']]
    assert [number(x) for x in lp.col_cost_] == model['c']
    assert lp.sense_ == highspy.ObjSense.kMinimize and number(lp.offset_) == model['offset']
    bound = lambda x: None if math.isinf(x) else number(x)
    assert [[bound(lo), bound(hi)] for lo, hi in zip(lp.col_lower_, lp.col_upper_)] == model['bounds']
    assert [[bound(lo), bound(hi)] for lo, hi in zip(lp.row_lower_, lp.row_upper_)] == [[r['lower'], r['upper']] for r in model['rows']]
    options = h.getOptions()
    save(OUT / f'{name}-highs-settings.json', {k:getattr(options, k) for k in dir(options)
                                            if not k.startswith('_') and isinstance(getattr(options, k), (bool, int, float, str))})
    start = time.monotonic_ns()
    run_status = h.run()
    solve_ns = time.monotonic_ns()-start
    sol, basis, info = h.getSolution(), h.getBasis(), h.getInfo()
    h.writeSolution(str(OUT / f'{name}-highs.sol'), 0)
    h.writeBasis(str(OUT / f'{name}-highs.bas'))
    return dict(reference='HiGHS 1.12.0', status=h.modelStatusToString(h.getModelStatus()),
                run_status=str(run_status), reported_objective=number(h.getObjectiveValue()),
                value_valid=sol.value_valid, dual_valid=sol.dual_valid,
                x=[number(x) for x in sol.col_value], row_dual=[number(x) for x in sol.row_dual],
                reduced_cost=[number(x) for x in sol.col_dual],
                row_activity=[number(x) for x in sol.row_value], solve_elapsed_ns=solve_ns,
                lp_iterations=info.simplex_iteration_count,
                basis=dict(valid=basis.valid, column_status=[str(x) for x in basis.col_status],
                           row_status=[str(x) for x in basis.row_status]),
                original_import_comparison='All coefficients, objective, bounds and name orders equal',
                ray='Unavailable; no ray requested/constructed for Optimal request',
                feasible_start='Returned x is a numerical candidate, checked separately')


def scip(name, rec):
    import pyscipopt
    s = pyscipopt.Model()
    s.printVersion()
    s.readProblem(str(OUT / f'{name}.mps'))
    s.setPresolve(pyscipopt.SCIP_PARAMSETTING.OFF)
    s.setHeuristics(pyscipopt.SCIP_PARAMSETTING.OFF)
    s.setSeparating(pyscipopt.SCIP_PARAMSETTING.OFF)
    requested = {'limits/time':10.0, 'parallel/maxnthreads':1, 'lp/threads':1,
                 'randomization/randomseedshift':0, 'randomization/permutationseed':0,
                 'randomization/lpseed':0, 'lp/iterlim':10000, 'lp/rootiterlim':10000,
                 'numerics/feastol':1e-7, 'numerics/dualfeastol':1e-7,
                 'propagating/maxrounds':0, 'propagating/maxroundsroot':0}
    available = s.getParams()
    for key, value in requested.items():
        assert key in available, 'unsupported setting: '+key
        s.setParam(key, value)
    save(OUT / f'{name}-scip-settings.json', s.getParams())
    variables = {v.name:v for v in s.getVars(transformed=False)}
    constraints = {c.name:c for c in s.getConss(transformed=False)}
    assert set(variables) == set(rec['column_names']) and set(constraints) == set(rec['row_names'])
    model = rec['model']
    bound = lambda x: None if s.isInfinity(abs(x)) else number(x)
    for j, label in enumerate(rec['column_names']):
        v = variables[label]
        assert number(v.getObj()) == model['c'][j]
        assert [bound(v.getLbOriginal()), bound(v.getUbOriginal())] == model['bounds'][j]
    for row, label in zip(model['rows'], rec['row_names']):
        c = constraints[label]
        expected = {rec['column_names'][j]:value for j, value in row['a']}
        assert {k:number(v) for k,v in s.getValsLinear(c).items()} == expected
        assert [bound(s.getLhs(c)), bound(s.getRhs(c))] == [row['lower'], row['upper']]
    assert s.getObjectiveSense() == 'minimize' and number(s.getObjoffset()) == model['offset']
    start = time.monotonic_ns()
    s.optimize()
    solve_ns = time.monotonic_ns()-start
    result = dict(reference='SCIP 10.0.0 / SoPlex 8.0.0 / PySCIPOpt 6.0.0',
                  status=str(s.getStatus()), solve_elapsed_ns=solve_ns,
                  lp_iterations=s.getNLPIterations(),
                  original_import_comparison='All coefficients, objective, bounds and name mappings equal',
                  basis='Unavailable; post-solve LP basis is not exposed in this capture',
                  ray='Unavailable; no ray requested/constructed for Optimal request',
                  feasible_start='Returned x is a numerical candidate, checked separately')
    sol = s.getBestSol()
    if sol is not None:
        result.update(x=[number(s.getSolVal(sol, variables[v])) for v in rec['column_names']],
                      reported_objective=number(s.getSolObjVal(sol)), value_valid=True)
        s.writeSol(sol, str(OUT / f'{name}-scip.sol'))
    try:
        result.update(row_dual=[number(s.getDualsolLinear(constraints[c])) for c in rec['row_names']],
                      reduced_cost=[number(s.getVarRedcost(variables[v])) for v in rec['column_names']],
                      dual_valid=True)
    except Exception as error:
        result.update(dual_valid=False, dual_error=repr(error))
    return result


def worker(name, reference):
    start = time.monotonic_ns()
    rec = json.loads((OUT / f'{name}-model.json').read_text())
    result = (highs if reference == 'highs' else scip)(name, rec)
    result.update(model_file_sha256=sha(OUT / f'{name}-model.json'),
                  decoded_source_sha256=sha(OUT / f'{name}.mps'),
                  executable_identity_sha256=sha(OUT / 'reference-identity.json'),
                  runner_sha256=sha(Path(__file__)),
                  settings_sha256=sha(OUT / f'{name}-{reference}-settings.json'),
                  worker_elapsed_ns=time.monotonic_ns()-start,
                  observed_worker_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  authority='Untrusted offline numerical candidate; no exact certificate')
    save(OUT / f'{name}-{reference}-candidate.json', result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker', nargs=2, metavar=('MODEL', 'REFERENCE'))
    args = parser.parse_args()
    if args.worker:
        worker(*args.worker)
    else:
        journal = OUT / 'solves.jsonl'
        assert not journal.exists(), 'no retry; invocation slots are single-shot'
        for name in ('afiro', 'adlittle', 'sc50b'):
            for reference in ('highs', 'scip'):
                command = [PYTHON, str(Path(__file__).resolve()), '--worker', name, reference]
                start = time.monotonic_ns()
                prefix = OUT / f'{name}-{reference}'
                with prefix.with_suffix('.stdout').open('wb') as stdout, prefix.with_suffix('.stderr').open('wb') as stderr:
                    child = subprocess.Popen(command, stdout=stdout, stderr=stderr, start_new_session=True)
                    try:
                        code = child.wait(timeout=30)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        child.wait()
                        code = 'Timeout'
                receipt = dict(name=name, reference=reference, command=command,
                               elapsed_ns=time.monotonic_ns()-start, exit_code=code)
                with journal.open('a') as stream:
                    stream.write(json.dumps(receipt)+'\n')
                print(json.dumps(receipt), flush=True)
