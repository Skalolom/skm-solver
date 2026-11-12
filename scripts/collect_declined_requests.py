"""Re-extract ticket 26 inputs from immutable retained captures, never generators."""
import gzip
import hashlib
import json
import pathlib

from evaluate_planning_readiness import Capture
from evaluate_sparse_safeguards import fields

ROOT = pathlib.Path(__file__).resolve().parents[1]
HISTORY = {
    'docs/benchmarks/acceptance-challenge-v1-2026-11-10.txt.gz': '4210d3e0544741309ede4717029fbf9495603a9790e079bcce062a5171240b4e',
    'docs/benchmarks/fresh-acceptance-v1-2026-11-09.txt.gz': '7cfde9ca83526171dac750fb224088e7173fdf6bdff89b72f6a063fcf4563f19',
    'docs/benchmarks/planning-readiness-reference-v1-2026-11-10.txt.gz': '60117021ce9c14b99c82095536621b8a81889f459b87e9962c1ebea3dc26b785',
    'docs/benchmarks/planning-readiness-v1-2026-11-10/manifest.json': 'e249970aaa4d602b501d54424ca871bb6f4d9226559a71752a66c1c0905af397',
}


def check_history():
    for path, expected in HISTORY.items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == expected, ('changed retained history', path)


def fresh_requests(path):
    cases, systems = {}, {}
    name = path.name.split('-v1-')[0]
    result = []
    with gzip.open(path, 'rt') as source:
        for line in source:
            if line.startswith('F_CASE '):
                row = fields(line)
                assert row['case'] not in cases
                cases[row['case']] = row
            elif line.startswith('F_SYSTEM '):
                row = fields(line)
                key = row['case'], row['direction'], row['pattern']
                assert key not in systems
                systems[key] = row
            elif line.startswith('F_RESULT '):
                row = fields(line)
                case = cases[row['case']]
                # All declined large requests, plus explicit pre-existing
                # singular and outside-f64 controls. Retain every repetition.
                control = row['case'] in ('singular', 'singular-n2-p0-s0', 'unrepresentable', 'outside-f64')
                if not control and not (int(case['n']) > 20 and row['outcome'] != 'Supported'):
                    continue
                system = systems[row['case'], row['direction'], row['pattern']]
                identity = '/'.join([name, row['case'], row['direction'], row['pattern'],
                                     row['budget'], row['round']])
                result.append(dict(id=identity, source=str(path.relative_to(ROOT)), n=int(case['n']),
                    matrix=case['matrix'], rhs=system['rhs'], known=system['known'],
                    direction=row['direction'], rows=case['rows'], columns=case['columns'],
                    revision='retained-fresh', order=row['order'], basis=case['case'],
                    candidate=row['candidate'], outcome=row['outcome'], role='DiagnosticCandidate',
                    forward_limit='1e-10', backward_limit='1e-12',
                    evidence=dict(case=case, system=system, result=line.rstrip('\n'))))
            elif line.startswith('F_INVALID '):
                row = fields(line)
                # Matrix import failed before any RHS request; do not invent one.
                result.append(dict(id=name+'/import/'+row['case'], source=str(path.relative_to(ROOT)),
                    n=int(row['n']), matrix=row['matrix'], rhs='none', known='none', direction='Normal',
                    rows='none', columns='none', revision='import', order='none', basis=row['case'],
                    candidate='none', outcome='NonfiniteInput', role='MatrixImport',
                    forward_limit='1e-10', backward_limit='1e-12', evidence=dict(result=line.rstrip('\n'))))
    return result


def planning_requests():
    """Every declined >20-row lifecycle request, including every cap/repeat.

    Matrices come directly from S_MATRIX at the event's actual revision.
    Requests with no returned values stay unavailable. S_STEP retains scalar
    diagnostics, not vector bits, so it cannot supply an offline candidate.
    """
    requests = []
    sessions, matrices, events, steps, pending = {}, {}, {}, {}, {}
    expected_unknown = set()
    report = ROOT/'docs/benchmarks/planning-readiness-reference-v1-2026-11-10.txt.gz'
    with gzip.open(report, 'rt') as source:
        for line in source:
            if line.startswith('ANSWER_REFERENCE '):
                row = json.loads(line.split(' ', 1)[1])
                if row['reference'] == 'UnavailableGeneralSparse':
                    expected_unknown.add((row['case'], row['op']))
    observed_unknown = set()
    def finish(name):
        session = sessions[name]
        for key in [key for key in pending if key[0] == name]:
            row, request_line = pending[key]
            event, event_line = events[key]
            if event['outcome'] == 'Accepted':
                continue
            assert row['values'] == 'none', 'declined operational request returned an answer'
            matrix_row = matrices[row['case'], event['revision']]
            n = int(matrix_row['n'])
            flat = ['0000000000000000']*(n*n)
            seen = set()
            for encoded in matrix_row['entries'].split(','):
                i, j, bits = encoded.split(':')
                i, j = int(i), int(j)
                assert 0 <= i < n and 0 <= j < n and (i, j) not in seen
                seen.add((i, j))
                flat[i*n+j] = bits
            request = dict(id='planning/'+row['case']+'/'+row['op'],
                source='docs/benchmarks/planning-readiness-v1-2026-11-10',
                n=n, matrix=','.join(flat), rhs=row['rhs'], known=row['known'],
                direction=row['direction'], rows=session['rows'], columns=session['columns'],
                revision=event['revision'], order=event['order'],
                basis=row['case'].split('/')[1].split(':', 1)[-1],
                candidate=row['values'], outcome=event['outcome'], role='OperationalRequest',
                forward_limit=session['forward_limit'], backward_limit=session['backward_limit'],
                evidence=dict(session=session, matrix=matrix_row, event=event_line,
                              steps=steps.get(key, []), request=request_line))
            requests.append(request)
            report_key = row['case'], int(row['op'])
            if report_key in expected_unknown:
                observed_unknown.add(report_key)

    for line in Capture(ROOT/'docs/benchmarks/planning-readiness-v1-2026-11-10'):
        prefix = line.split(' ', 1)[0]
        if prefix == 'S_SESSION':
            session = fields(line)
            sessions[session['case']] = session
        elif prefix == 'S_END':
            name = fields(line)['case']
            finish(name)
            sessions.pop(name)
            # A fresh child session may be interleaved with its parent.
            # Retain active parents, release completed evidence immediately.
            for table in (matrices, events, steps, pending):
                for key in [key for key in table if key[0] == name]:
                    del table[key]
        elif prefix in ('S_MATRIX', 'S_EVENT', 'S_STEP', 'S_REQUEST'):
            row = fields(line)
            session = sessions[row['case']]
            if int(session['n']) <= 20:
                continue
            key = row['case'], row.get('op', row.get('revision'))
            if prefix == 'S_MATRIX':
                matrices[key] = row
            elif prefix == 'S_EVENT':
                events[key] = (row, line.rstrip('\n'))
            elif prefix == 'S_STEP':
                steps.setdefault(key, []).append(row)
            else:
                pending[key] = row, line.rstrip('\n')
    assert observed_unknown == expected_unknown, 'missing planning reference gaps'
    # The old report emits one representative of each repeated actual system.
    assert len(expected_unknown) == 64
    assert sum('challenge:signed-cycle-n37-' in r['id'] for r in requests) == 320
    return requests


def collect_requests():
    check_history()
    requests = []
    for path in list(HISTORY)[:2]:
        requests.extend(fresh_requests(ROOT/path))
    requests.extend(planning_requests())
    return sorted(requests, key=lambda row: row['id'])
