"""Frozen ticket-70 LP inputs and offline worked references, never packets."""
import copy
from fractions import Fraction as Q

from demonstrate_bounded_certificate import cases as optimal_cases
from demonstrate_status_certificate import cases as status_cases


def h(value):
    return float(value).hex()


def request(claim):
    return dict(claim=claim, confidence='Unknown', mapping='Original')


def families():
    path = lambda n: [[2 if i == j else -1 if abs(i-j) == 1 else 0
                       for j in range(n)] for i in range(n)]
    return {
        'signed-path': path(3),
        'signed-band': [[4, -1, .5, 0], [-1, 4, -1, .5], [.5, -1, 4, -1], [0, .5, -1, 4]],
        'nonnormal': [[1, 16, 0], [0, 1, 16], [0, 0, 1]],
        'indefinite': [[1, 2], [2, -1]],
        'saddle': [[2, 0, 1], [0, 2, 1], [1, 1, 0]],
        'rotation': [[0, -1], [1, 0]],
        'orthogonal': [[.5, .5, .5, .5], [.5, -.5, .5, -.5],
                       [.5, .5, -.5, -.5], [.5, -.5, -.5, .5]],
        'fill-arrow': [[4, 1, -1, 1, -1], [1, 4, 0, 0, 0],
                       [-1, 0, 4, 0, 0], [1, 0, 0, 4, 0], [-1, 0, 0, 0, 4]],
        'graded': [[v*scale for v in row] for row, scale in zip(path(3), [2.**-30, 1., 2.**30])],
    }


def model_for(matrix):
    n = len(matrix)
    rows = []
    for row in matrix:
        lower = sum(map(Q, row))
        # Family data are dyadic and every row sum/envelope is exactly binary64.
        assert Q(float(lower)) == lower and Q(float(lower+1)) == lower+1
        rows.append(dict(a=[[j, h(v)] for j, v in enumerate(row) if v],
                         lower=h(lower), upper=h(lower+1)))
    return dict(revision='breadth-family-1', sense='min', offset=h(7), c=list(map(h, matrix[0])),
                rows=rows, bounds=[[None, None] for _ in range(n)])


def cases():
    output = []
    def add(name, value, truth, argument, *, steps=2_000_000, required=None, family='control', source=None):
        output.append(dict(name=name, input=copy.deepcopy(value), truth=truth, reference=argument,
                           steps=steps, required=required, family=family, source=source))
    opt = {r['name']: r for r in optimal_cases()}
    for name in ('mixed-optimal', 'mixed-gap', 'max-Gap', 'misleading-rounded-third',
                 'discarded-exact-candidate', 'subnormal', 'near-singular-refusal',
                 'lineality-no-vertex', 'box-0.125', 'unsupported-Scaled', 'composed-box-payload-refusal'):
        row = opt[name]
        lower = row['expected']['lower']
        optimum = (row['expected']['upper'] if name == 'max-Gap' else lower)
        if name in ('near-singular-refusal', 'lineality-no-vertex'):
            optimum = '1'
        if name == 'composed-box-payload-refusal':
            optimum = '0'
        if name == 'unsupported-Scaled':
            optimum = '2/3'
        value = dict(model=row['input']['model'], requests=[row['input']['request']])
        add('retained68-'+name, value, dict(status='Optimal', optimum=optimum), row['reference'],
            required=row['expected']['status'], source='bounded-certificate-construction-v2:'+name)
    stat = {r['name']: r for r in status_cases()}
    for name in ('mixed-farkas', 'mixed-ray', 'inconsistent-equalities', 'descent-without-start',
                 'subnormal-ray', 'existing-ray-beyond-prefix', 'upper-only-max-ray',
                 'Fixed-confidence', 'Box-confidence'):
        row = stat[name]
        truth = 'Infeasible' if name in ('descent-without-start', 'Fixed-confidence', 'Box-confidence') else (
            'Unbounded' if 'ray' in name else 'Infeasible')
        value = dict(model=row['input']['model'], requests=[row['input']['request']])
        add('retained69-'+name, value, dict(status=truth), row['reference'], required=row['expected'],
            source='status-certificate-construction-v1:'+name)
    value = copy.deepcopy(next(row['input'] for row in output if row['name'] == 'retained69-mixed-farkas'))
    value['requests'] = [request('Optimal'), request('Infeasible')]
    add('shared-optimal-then-farkas', value, dict(status='Infeasible'),
        'Same mixed-row contradiction as retained69-mixed-farkas; first failed Optimal search is charged.', required='Infeasible')
    add('shared-tight-farkas-refusal', value, dict(status='Infeasible'),
        'Same existing Farkas witness; 500k total cannot fund envelope, failed Optimal search and status encoding reservation.',
        steps=500000, required='ResourceLimit')
    value = dict(model=dict(revision='shared-free-1', sense='min', offset=h(3), c=[h(1)], rows=[],
                            bounds=[[None, None]]), requests=[request(c) for c in ('Optimal', 'Infeasible', 'Unbounded')])
    add('shared-three-claims', value, dict(status='Unbounded'), 'Free x: start0, direction-1, slope-1. First two failed searches consume the same allowance.', required='Unbounded')
    for family, matrix in families().items():
        model = model_for(matrix)
        optimum = str(Q(7)+sum(map(Q, matrix[0])))
        argument = 'x=ones satisfies all row lower sides. Objective is 7+first original row activity, hence >=7+first lower RHS; equality is attained. No finite variable box or final witness is an input.'
        add(family+'-optimal', dict(model=model, requests=[request('Optimal')]),
            dict(status='Optimal', optimum=optimum), argument, family=family)
        value = copy.deepcopy(model)
        order = list(reversed(range(len(matrix))))
        value['c'] = [model['c'][j] for j in order]
        value['bounds'] = [model['bounds'][j] for j in order]
        value['rows'] = [dict(a=sorted([[order.index(j), v] for j, v in row['a']]),
                              lower=row['lower'], upper=row['upper']) for row in reversed(model['rows'])]
        add(family+'-ordered', dict(model=value, requests=[request('Optimal')]),
            dict(status='Optimal', optimum=optimum), argument+' Original rows/columns reversed; objective remains original first row.', family=family)
        value = copy.deepcopy(model)
        value['bounds'] = [[h(0), h(0)] for _ in matrix]
        assert any(float.fromhex(row['lower']) > 0 for row in value['rows'])
        add(family+'-farkas', dict(model=value, requests=[request('Infeasible')]),
            dict(status='Infeasible'), 'Fixed original x=0 gives activity0; at least one strictly positive row lower RHS contradicts it. Signed row and free fixed-bound multipliers must cancel exactly.', family=family)
        value = copy.deepcopy(model)
        value['c'] = [h(0)]*len(matrix)+[h(-1)]
        value['bounds'].append([None, None])
        for row, original in zip(value['rows'], matrix):
            if original[0]:
                row['a'].append([len(matrix), h(-original[0])])
        add(family+'-ray', dict(model=value, requests=[request('Unbounded')]),
            dict(status='Unbounded'), 'New column is minus original column0. Start(ones,0) satisfies rows. Ray(e0,1) cancels both columns exactly and improves objective by-1; all coordinates are free.', family=family)
    for n in (13, 65):
        matrix = [[2 if i == j else -1 if abs(i-j) == 1 else 0 for j in range(n)] for i in range(n)]
        model = model_for(matrix)
        add('dimension-'+str(n), dict(model=model, requests=[request(c) for c in ('Optimal', 'Infeasible', 'Unbounded')]),
            dict(status='Optimal', optimum='8'), 'Same signed-path bound/ones proof; dimensions exceed both declared construction domains.', required='ResourceLimit', family='beyond-domain')
    assert len(output) <= 64
    return output


def check_reference(row):
    """Offline independent expectation comparison; no construction use."""
    result, truth = row['result'], row['truth']
    if row['required'] is not None:
        assert result['status'] == row['required'], row['name']
    if result['status'] in ('Optimal', 'Gap', 'Infeasible', 'Unbounded'):
        if result['status'] in ('Optimal', 'Gap'):
            assert truth['status'] == 'Optimal', row['name']
            optimum = Q(truth['optimum'])
            assert Q(result['lower']) <= optimum <= Q(result['upper']), row['name']
            if result['status'] == 'Optimal':
                assert Q(result['lower']) == optimum == Q(result['upper']), row['name']
        else:
            assert result['status'] == truth['status'], row['name']
