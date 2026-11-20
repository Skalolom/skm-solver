"""Preselected mathematical controls from approved ticket 83; no solver."""
import copy
import sys
from typing import Any


def model(c, *, rows=None, bounds=None, sense='min', offset=0., revision='control'):
    return dict(c=c, rows=rows or [], bounds=bounds if bounds is not None else
                [[None, None] for _ in c], sense=sense, offset=offset, revision=revision)


def packet(m, x, multipliers, *, claim='Qualified', ray=None):
    return dict(x=x, multipliers=multipliers, ray=ray or [0.]*len(x), claim=claim,
                revision=m['revision'], mapping='Original')


def controls():
    output: list[dict[str, Any]] = []

    def add(name, m, p, status, settings=None):
        output.append(dict(name=name, category='hand-control', model=m, packet=p,
                           expected_status=status, settings=settings or {}))

    m = model([1.], rows=[dict(a=[[0, 3.]], lower=1., upper=1.)], revision='H1')
    p = packet(m, [1/3], {'row:0:equal': -1/3})
    add('H1', m, p, 'OptimalWithinTolerances')
    add('H1-zero-primal', m, p, 'NumericalFailure', {'tolerances': [0., 1e-7, 1e-7]})
    t = 2.**-1074
    m = model([1.], rows=[dict(a=[[0, 3*t]], lower=t, upper=t)], revision='H2')
    add('H2', m, packet(m, [1/3], {'row:0:equal': -sys.float_info.max}), 'NumericalFailure')
    m = model([2.], bounds=[[1., 2.]], sense='max', offset=3., revision='H3')
    p = packet(m, [2.], {'variable:0:lower': 0., 'variable:0:upper': 2.})
    add('H3', m, p, 'OptimalWithinTolerances')
    m = model([0.], bounds=[[1., 0.]], revision='H4')
    add('H4', m, packet(m, [0.], {'variable:0:lower': 1., 'variable:0:upper': 1.},
                       claim='Infeasible'), 'InfeasibleValidated')
    m = model([-1.], bounds=[[0., None]], revision='H5')
    add('H5', m, packet(m, [0.], {'variable:0:lower': 0.}, claim='Unbounded', ray=[1.]),
        'UnboundedValidated')
    m = model([2.**-30], revision='H6')
    add('H6', m, packet(m, [0.], {}), 'OptimalWithinTolerances')
    m = model([0.], rows=[dict(a=[[0, 1.]], lower=v, upper=v) for v in (0., 2.**-30)], revision='H7')
    add('H7', m, packet(m, [0.], {'row:0:equal': 0., 'row:1:equal': 0.}), 'OptimalWithinTolerances')
    m = model([1., 0., 0.], rows=[dict(a=[[0, 1.], [1, 1.]], lower=1., upper=1.)],
              bounds=[[0., None], [None, None], [None, None]], revision='H8')
    add('H8', m, packet(m, [0., 1., 0.], {'row:0:equal': 0., 'variable:0:lower': 1.}),
        'OptimalWithinTolerances')
    m = model([1.], rows=[dict(a=[[0, -1.]], lower=None, upper=0.) for _ in range(2)], revision='H9')
    add('H9', m, packet(m, [0.], {'row:0:upper': 1., 'row:1:upper': 0.}), 'OptimalWithinTolerances')
    m = model([0.], rows=[dict(a=[], lower=1., upper=1.)], revision='H10')
    add('H10', m, packet(m, [0.], {'row:0:equal': -1.}, claim='Infeasible'), 'InfeasibleValidated')
    m = model([1.], rows=[dict(a=[], lower=0., upper=0.)], revision='H11')
    add('H11', m, packet(m, [0.], {'row:0:equal': 0.}, claim='Unbounded', ray=[-1.]), 'UnboundedValidated')
    by_name = {v['name']: v for v in output}

    def variant(name, source, status):
        value = copy.deepcopy(by_name[source])
        value.update(name=name, category='boundary-control', expected_status=status)
        output.append(value)
        return value

    variant('invalid-dimensions', 'H3', 'Invalid')['packet']['x'] = []
    variant('invalid-nan', 'H3', 'Invalid')['model']['c'] = [float('nan')]
    variant('invalid-infinity', 'H3', 'Invalid')['model']['offset'] = float('inf')
    variant('stale-revision', 'H3', 'Invalid')['packet']['revision'] = 'old'
    variant('unsupported-mapping', 'H3', 'Invalid')['packet']['mapping'] = 'Scaled'
    variant('negative-multiplier', 'H3', 'Invalid')['packet']['multipliers']['variable:0:upper'] = -2.
    variant('zero-budget', 'H3', 'ResourceLimit')['settings'] = {'steps': 0}
    variant('forced-timeout', 'H3', 'NoConclusion')['settings'] = {'seconds': 0.}
    variant('bad-ray-start', 'H5', 'NumericalFailure')['packet']['x'] = [-1.]
    variant('near-farkas-not-proof', 'H4', 'NumericalFailure')['packet']['multipliers']['variable:0:upper'] += 2.**-40
    variant('fixed-confidence', 'H3', 'OptimalWithinTolerances')['packet']['declaration'] = {'kind': 'Fixed'}
    box = dict(kind='Box', coefficient_radii=[], row_lower_radii=[], row_upper_radii=[],
               variable_lower_radii=[0.], variable_upper_radii=[0.])
    variant('zero-box-confidence', 'H3', 'OptimalWithinTolerances')['packet']['declaration'] = box
    variant('invalid-box-confidence', 'H3', 'OptimalWithinTolerances')['packet']['declaration'] = {
        **box, 'variable_upper_radii': [-1.]}
    for name, f, b, status in [('invalid-zero-forward', 0., 1e-12, 'Invalid'),
                              ('valid-zero-backward-supported-request', 1e-10, 0., 'UnsupportedRequest')]:
        output.append(dict(name=name, category='supported-basis-boundary', forward_limit=f,
                           backward_limit=b, expected_status=status))
    return output
