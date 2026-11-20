#!/usr/bin/env python3
"""Independent original-coordinate checker CLI for the ticket-75 investigation.

Reuse ticket 74's solver-free dyadic arithmetic without changing historical
captures. All row/bound signs, stationarity and objectives are checked. The
signed multipliers are already in original coordinates; no clipping/repair.
"""
import argparse
import json
from pathlib import Path

import check_application_candidates as independent
from documented_application import require, save, sha


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('name')
    parser.add_argument('reference', choices=('highs', 'scip'))
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    require(not args.output.exists(), 'refuse to overwrite a check')
    require(Path(args.name).name == args.name, 'plain model name required')
    independent.OUT = args.directory
    previous = [json.loads(p.read_text()) for p in args.directory.glob('*-check.json')]
    require(len(previous) < 8, 'shared candidate pass allowance')
    meter = independent.Arithmetic()
    meter.steps = sum(r['arithmetic_operations'] for r in previous)
    # The reused checker has a stricter 5M operation limit than the 10M plan.
    result = independent.check(args.name, args.reference, meter)
    result.update(wrapper_sha256=sha(__file__),
                  multiplier_mapping='min: c-A^T*pi-rc=0; pi/rc>=0 selects original lower side, <0 upper; equality/fixed unrestricted',
                  exact_reported_objective_agreement=result['reported_objective_error'] == '0')
    result['exactly_valid_optimal_witness'] = (result['exactly_valid_optimal_witness'] and
                                             result['returned_status'].lower() == 'optimal')
    save(args.output, result)
    print(json.dumps(result))
