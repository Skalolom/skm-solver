"""Independent exact supplied-bit validator for ticket 60 evidence.

Rationals are offline truth only. Re-executing the floating gate checks trace
integrity; exact substitution, not that replay, authorizes reported conclusions.
"""
from fractions import Fraction as Q

from contract_probe_gate import gate


def exact_packet(model, packet):
    x, y, d = (list(map(Q, packet[k])) for k in ('x', 'y', 'd'))
    c = list(map(Q, model['c']))
    primal, ray, station = [], [], c[:]
    farkas = [Q(0)]*len(c)
    signs = True
    lower = upper = Q(model['offset'])
    margin = Q(0)
    for i, row in enumerate(model['rows']):
        a, b = [(j, Q(v)) for j, v in row['a']], Q(row['b'])
        p = sum((v*x[j] for j, v in a), Q(0))-b
        r = sum((v*d[j] for j, v in a), Q(0))
        primal.append(p)
        ray.append(r)
        signs &= row['sense'] == 'eq' or y[i] >= 0
        for j, v in a:
            station[j] += v*y[i]
            farkas[j] += v*y[i]
        lower -= b*y[i]
        margin += b*y[i]
    upper += sum((v*w for v, w in zip(c, x)), Q(0))
    slope = sum((v*w for v, w in zip(c, d)), Q(0))
    feasible = all(p == 0 if row['sense'] == 'eq' else p <= 0
                   for row, p in zip(model['rows'], primal))
    recession = all(p == 0 if row['sense'] == 'eq' else p <= 0
                    for row, p in zip(model['rows'], ray))
    return dict(Optimal=bool(feasible and signs and not any(station) and upper == lower),
                Infeasible=bool(signs and not any(farkas) and margin < 0),
                Unbounded=bool(feasible and recession and slope < 0),
                primal=list(map(str, primal)), station=list(map(str, station)),
                ray=list(map(str, ray)), upper=str(upper), lower=str(lower),
                farkas_margin=str(margin), slope=str(slope))


def validate_packet(model, packet, result, *, term_limit=None):
    """Public evidence seam: reject corrupt traces, budgets and false statuses."""
    assert result == gate(model, packet, term_limit=term_limit), 'changed gate trace or budget'
    assert 0 <= result['terms'] <= result['limit']
    reference = exact_packet(model, packet)
    if result['status'] in ('Optimal', 'Infeasible', 'Unbounded'):
        assert reference[result['status']], 'false original-model conclusion'
    # Independently enclose each reported residual/stationarity/objective bound.
    if 'rows' in result:
        claim = packet['claim']
        if claim != 'Infeasible':
            for measured, exact in zip(result['rows'], reference['primal']):
                assert Q(measured['primal'][0]) <= Q(exact) <= Q(measured['primal'][1])
        if claim != 'Unbounded':
            for j, measured in enumerate(result['station']):
                exact = Q(reference['station'][j])-(Q(model['c'][j]) if claim == 'Infeasible' else 0)
                assert Q(measured[0]) <= exact <= Q(measured[1])
        if claim == 'Optimal':
            for field, exact in [('objective', 'upper'), ('lower', 'lower')]:
                assert Q(result[field][0]) <= Q(reference[exact]) <= Q(result[field][1])
        if claim == 'Unbounded':
            for measured, exact in zip(result['rows'], reference['ray']):
                assert Q(measured['ray'][0]) <= Q(exact) <= Q(measured['ray'][1])
        if claim in ('Infeasible', 'Unbounded'):
            exact = reference['farkas_margin' if claim == 'Infeasible' else 'slope']
            assert Q(result['margin'][0]) <= Q(exact) <= Q(result['margin'][1])
    return reference


def validate_inventory(records, expected):
    """Require exact identity coverage and additive inherited plus new work."""
    seen = set()
    for record in records:
        key = record['identity']
        assert key in expected and key not in seen, 'unexpected/duplicate identity'
        seen.add(key)
        assert record['inherited'] == expected[key], 'changed inherited work'
        assert record['combined_terms'] == record['inherited']['terms']+record['gate']['terms'], 'undercharged work'
    assert seen == expected.keys(), 'missing identity'


def validate_ratio(model, x, direction, claim):
    """Exact offline ratio oracle for the degenerate-bound control only.

    Returns all attaining rows, not an invented unique leaving variable. This
    is not part of the binary64 gate and cannot authorize an LP status.
    """
    ratios = {}
    for i, row in enumerate(model['rows']):
        assert row['sense'] == 'le'
        slack = Q(row['b'])-sum((Q(v)*Q(x[j]) for j, v in row['a']), Q(0))
        denominator = sum((Q(v)*Q(direction[j]) for j, v in row['a']), Q(0))
        assert slack >= 0
        if denominator > 0:
            ratios[i] = slack/denominator
    assert ratios, 'no eligible denominator; not a status proof'
    step = min(ratios.values())
    assert claim == dict(step=str(step), leaving=[i for i, v in ratios.items() if v == step]), 'false ratio or unique-winner assertion'


def validate_bound_packet(record, model, packet, *, term_limit=None):
    """Bind a status to immutable original objective, bounds and packet bits."""
    assert record['model'] == model and record['packet'] == packet, 'changed model identity or packet'
    return validate_packet(model, packet, record['result'], term_limit=term_limit)


def validate_summary(summary, expected):
    """Publication totals must come from validated records, including refusals."""
    assert summary == expected, 'changed outcomes or erased historical evidence'


def validate_annotations(evidence):
    """Published labels/ratio claims must not upgrade the checked mathematics."""
    assert evidence['ratio_control'] == dict(step='0', leaving=[0, 1],
        authority='offline rational bound ratios'), 'false published ratio decision'
    for record in evidence['requests']:
        if record['status'] == 'Tested':
            assert record['operational_supported'] is False, 'candidate relabelled as supported'
            assert record['source_confidence'] == 'Unknown/Unavailable; nominal diagnostics only', 'unsupported source confidence'


def validate_costs(costs):
    """Validate measured phase conservation and the frozen resource meanings."""
    phases = ('reference_basis_ns', 'reference_gate_validation_ns', 'gate_ns',
              'output_write_ns', 'unassigned_worker_ns')
    times = [costs[k] for k in (*phases, 'worker_total_ns', 'supervisor_wall_ns')]
    times += [r['elapsed_ns'] for r in costs['decode'].values()]
    assert all(type(v) is int and v >= 0 for v in times), 'negative/noninteger time'
    assert costs['worker_total_ns'] == sum(costs[k] for k in phases)+sum(
        r['elapsed_ns'] for r in costs['decode'].values()), 'unassigned/overlapping phase time'
    assert costs['worker_total_ns'] <= 600*10**9, 'worker duration limit'
    assert costs['supervisor_wall_ns'] >= costs['worker_total_ns'], 'invalid enclosing timer'
    assert costs['numerical_new_counts'] == dict(solves=0, factors=0, corrections=0, inverse_proofs=0), 'new numerical work'
    assert costs['proposal_fill_entries'] == costs['eta_payload_bytes'] == 0
    assert costs['backend_lu_fill_bytes'] == 'Unavailable'
    assert costs['hard_memory_bound'] == 'Unavailable: sampling cannot exclude transient over-limit allocations', 'false hard memory claim'
    assert costs['enforcement'] == 'sampled resident memory, not a hard instantaneous allocation limit'
    assert costs['sample_interval_seconds'] == .05
    assert type(costs['rss_samples']) is int and costs['rss_samples'] > 0
    for key in ('worker_peak_rss_bytes', 'sampled_worker_rss_bytes'):
        assert type(costs[key]) is int and 0 < costs[key] <= 1024**3, 'observed memory limit breach'
    assert type(costs['output_bytes']) is int and costs['output_bytes'] > 0
