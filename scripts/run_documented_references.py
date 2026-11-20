#!/usr/bin/env python3
"""Bounded offline references, with a new SCIP capture preserving linear rows.

Uses the pinned ticket-74 environment after digest checks. Model coefficients
and bounds are unchanged. Modifiable constraints prevent singleton constraints
being replaced by local variable bounds, making original dual capture direct.
"""
import argparse
import json
import math
from pathlib import Path
import resource
import time

from documented_application import require, save, sha
import run_application_references as historical


def scip(name, record, output):
    import pyscipopt
    solver = pyscipopt.Model()
    solver.printVersion()
    solver.readProblem(str(output / f'{name}.mps'))
    solver.setPresolve(pyscipopt.SCIP_PARAMSETTING.OFF)
    solver.setHeuristics(pyscipopt.SCIP_PARAMSETTING.OFF)
    solver.setSeparating(pyscipopt.SCIP_PARAMSETTING.OFF)
    settings = {'limits/time':15.0, 'parallel/maxnthreads':1, 'lp/threads':1,
                'randomization/randomseedshift':0, 'randomization/permutationseed':0,
                'randomization/lpseed':0, 'lp/iterlim':20000, 'lp/rootiterlim':20000,
                'numerics/feastol':1e-7, 'numerics/dualfeastol':1e-7,
                'propagating/maxrounds':0, 'propagating/maxroundsroot':0,
                'constraints/linear/propfreq':-1, 'constraints/linear/tightenboundsfreq':-1,
                'misc/allowstrongdualreds':False, 'misc/allowweakdualreds':False}
    for key, value in settings.items():
        solver.setParam(key, value)
    variables = {v.name:v for v in solver.getVars(transformed=False)}
    constraints = {c.name:c for c in solver.getConss(transformed=False)}
    model = record['model']
    require(set(variables) == set(record['column_names']), 'SCIP column mapping')
    require(set(constraints) == set(record['row_names']), 'SCIP row mapping')
    number = lambda x: float(x).hex()
    bound = lambda x: None if solver.isInfinity(abs(x)) else number(x)
    for j, label in enumerate(record['column_names']):
        var = variables[label]
        require(number(var.getObj()) == model['c'][j], 'SCIP objective import')
        require([bound(var.getLbOriginal()), bound(var.getUbOriginal())] == model['bounds'][j], 'SCIP bound import')
        require(var.vtype() == 'CONTINUOUS', 'SCIP integrality mismatch')
    for row, label in zip(model['rows'], record['row_names']):
        cons = constraints[label]
        expected = {record['column_names'][j]:value for j, value in row['a']}
        require({k:number(v) for k,v in solver.getValsLinear(cons).items()} == expected, 'SCIP coefficient import')
        require([bound(solver.getLhs(cons)), bound(solver.getRhs(cons))] == [row['lower'], row['upper']], 'SCIP row side import')
        solver.setModifiable(cons, True)
    require(solver.getObjectiveSense() == 'minimize' and number(solver.getObjoffset()) == model['offset'], 'SCIP sense/offset import')
    save(output / f'{name}-scip-settings.json', dict(parameters=solver.getParams(),
         constraint_flags={label:{'modifiable':True} for label in record['row_names']}))
    start = time.monotonic_ns()
    solver.optimize()
    elapsed = time.monotonic_ns()-start
    sol = solver.getBestSol()
    result = dict(reference='SCIP 10.0.0 / SoPlex 8.0.0 / PySCIPOpt 6.0.0',
                  status=str(solver.getStatus()), solve_elapsed_ns=elapsed,
                  lp_iterations=solver.getNLPIterations(),
                  basis='Unavailable; no independently checked basis capture',
                  ray='Unavailable; no auxiliary ray solve for Optimal request',
                  original_import_comparison='All coefficients, bounds, objective, continuous types and name maps match',
                  capture_policy='All original linear constraints modifiable; propagation and dual reductions disabled',
                  feasible_start='Returned primal is an approximate candidate; independent check required')
    if sol is not None:
        result.update(x=[number(solver.getSolVal(sol, variables[v])) for v in record['column_names']],
                      reported_objective=number(solver.getSolObjVal(sol)), value_valid=True)
        solver.writeSol(sol, str(output / f'{name}-scip.sol'))
    try:
        result.update(row_dual=[number(solver.getDualsolLinear(constraints[c])) for c in record['row_names']],
                      reduced_cost=[number(solver.getVarRedcost(variables[v])) for v in record['column_names']],
                      dual_valid=True)
    except Exception as error:
        result.update(dual_valid=False, dual_error=repr(error))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('name')
    parser.add_argument('reference', choices=('highs', 'scip'))
    args = parser.parse_args()
    output, name = args.output, args.name
    require(Path(name).name == name, 'plain model name required')
    packet_path = output / f'{name}-{args.reference}-candidate.json'
    require(not packet_path.exists(), 'refuse to overwrite candidate')
    start = time.monotonic_ns()
    record = json.loads((output / f'{name}-model.json').read_text())
    identity_path = output / 'reference-identity.json'
    identity = json.loads(identity_path.read_text())
    env = Path(identity['executable']).parents[1]
    require(sha(identity['executable']) == identity['executable_sha256'], 'Python identity mismatch')
    for path, digest in identity['native_libraries'].items():
        require(sha(env / path) == digest, 'native dependency mismatch: '+path)
    historical.OUT = output
    result = historical.highs(name, record) if args.reference == 'highs' else scip(name, record, output)
    result.update(model_file_sha256=sha(output / f'{name}-model.json'),
                  decoded_source_sha256=sha(output / f'{name}.mps'),
                  executable_identity_sha256=sha(identity_path), runner_sha256=sha(__file__),
                  reused_highs_runner_sha256=sha(historical.__file__),
                  settings_sha256=sha(output / f'{name}-{args.reference}-settings.json'),
                  worker_elapsed_ns=time.monotonic_ns()-start,
                  observed_worker_peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                  authority='Untrusted offline numerical evidence; no exact certificate authority')
    save(packet_path, result)
