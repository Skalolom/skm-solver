"""Ticket-69 regressions at the requested construction/verification boundaries."""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from construct_status_certificate import construct
from verify_status_certificate import verify


def h(v):
    return float(v).hex()


def infeasible():
    # 1 <= 3x+z+f <= 6, x<=-1, z<=0, f=2 forces activity<=-1.
    return dict(model=dict(revision='status-worked-1', sense='min', offset=h(5),
        c=list(map(h, [1, 1, 0, -1])),
        rows=[dict(a=[[0, h(3)], [1, h(1)], [2, h(1)]], lower=h(1), upper=h(6))],
        bounds=[[None, h(-1)], [None, h(0)], [h(2), h(2)], [None, None]]),
        request=dict(claim='Infeasible', confidence='Unknown', mapping='Original'))


def unbounded():
    value = infeasible()
    # Same genuine two-sided row. Increasing z while decreasing free x keeps
    # its activity constant; f is fixed, and w has a finite two-sided bound.
    value['model'].update(c=list(map(h, [0, -1, 0, 0])),
                          bounds=[[None, None], [h(0), None], [h(2), h(2)], [h(-1), h(4)]])
    value['request']['claim'] = 'Unbounded'
    return value


class StatusCertificateTests(unittest.TestCase):
    def test_nontrivial_original_farkas(self):
        value = infeasible()
        result = construct(value)
        self.assertEqual(result['status'], 'Infeasible')
        self.assertLessEqual(result['ledger']['steps'], 2_000_000)
        self.assertEqual(verify(dict(**value, result=result))['status'], 'Infeasible')
        self.assertIsNone(result['gap'])

    def test_original_feasible_start_and_ray(self):
        value = unbounded()
        result = construct(value)
        self.assertEqual(result['status'], 'Unbounded')
        packet = result['certificate']['packet']
        self.assertEqual(packet['x'][2], '2')
        self.assertEqual(packet['d'][2:], ['0', '0'])
        reference = verify(dict(**value, result=result))
        self.assertTrue(reference['feasible'])
        self.assertTrue(reference['recession'])
        self.assertEqual(reference['slope'], '-1')

    def test_missing_start_cannot_authorize_unboundedness(self):
        value = unbounded()
        # Keep the same descent/recession direction but make f=2 incompatible
        # with 3x+z+f<=6 and the added x>=3,z>=0 bounds.
        value['model']['bounds'][0] = [h(3), None]
        result = construct(value)
        self.assertEqual(result['status'], 'Inconclusive')
        self.assertNotIn('certificate', result)
        self.assertEqual(verify(dict(**value, result=result))['authority'], 'None')

    def test_inconsistent_equalities_and_crossed_bounds(self):
        value = infeasible()
        value['model'].update(c=[h(0)], offset=h(0), bounds=[[None, None]], rows=[
            dict(a=[[0, h(1)]], lower=h(1), upper=h(1)),
            dict(a=[[0, h(1)]], lower=h(2), upper=h(2))])
        result = construct(value)
        self.assertEqual(result['status'], 'Infeasible')
        self.assertEqual(result['certificate']['packet']['y'], ['1', '-1'])
        verify(dict(**value, result=result))
        value['model'].update(rows=[], bounds=[[h(2), h(1)]])
        result = construct(value)
        self.assertEqual(result['status'], 'Infeasible')
        verify(dict(**value, result=result))

    def test_nondyadic_subnormal_and_original_max(self):
        for t in (1., 2.**-1074):
            value = infeasible()
            value['model'].update(c=[h(0)], offset=h(0), bounds=[[None, h(0)]],
                rows=[dict(a=[[0, h(3*t)]], lower=h(t), upper=h(2*t))])
            result = construct(value)
            self.assertEqual(result['status'], 'Infeasible')
            self.assertEqual(verify(dict(**value, result=result))['margin'], '-1')
            value['model'].update(c=[h(0), h(t)], sense='max', offset=h(5),
                bounds=[[None, None], [None, None]])
            value['request']['claim'] = 'Unbounded'
            result = construct(value)
            self.assertEqual(result['status'], 'Unbounded')
            self.assertEqual(result['certificate']['packet']['x'][0], '1/3')
            self.assertEqual(verify(dict(**value, result=result))['slope'], '-1')

    def test_shared_budget_exact_one_short_and_zero(self):
        value = unbounded()
        result = construct(value)
        steps = result['ledger']['steps']
        self.assertEqual(construct(value, steps=steps)['status'], 'Unbounded')
        for limit in (steps-1, 0):
            refused = construct(value, steps=limit)
            self.assertEqual(refused['status'], 'ResourceLimit')
            self.assertNotIn('certificate', refused)
            self.assertLessEqual(refused['ledger']['steps'], limit)
            self.assertEqual(verify(dict(**value, result=refused))['authority'], 'None')

    def test_rebound_corruptions(self):
        from verify_certified_gap import digest
        value = unbounded()
        value['result'] = construct(value)
        for key, coordinate, text in [('x', 2, '0'), ('d', 2, '1'), ('d', 3, '1'),
                                      ('d', 1, '-1'), ('d', 0, '0')]:
            damaged = copy.deepcopy(value)
            p = damaged['result']['certificate']['packet']
            p[key][coordinate] = text
            damaged['result']['certificate']['normalized_result']['packet_sha256'] = digest(p)
            with self.assertRaises(ValueError):
                verify(damaged)

    def test_exact_tiny_residual_and_farkas_signs_reject(self):
        from verify_certified_gap import digest
        value = infeasible()
        value['result'] = construct(value)
        # Rebind every identity after changing the model, so rejection must
        # follow from original-side mathematics, not only a stale hash.
        for mode in ('sign', 'tiny-residual'):
            damaged = copy.deepcopy(value)
            result = damaged['result']
            packet = result['certificate']['packet']
            if mode == 'sign':
                packet['y'][1] = '-1/2'
            else:
                damaged['model']['rows'][0]['a'].append([3, h(2.**-1074)])
            packet['model_sha256'] = digest(damaged['model'])
            result['model_sha256'] = digest(damaged['model'])
            checked = result['certificate']['normalized_result']
            checked.update(model_sha256=digest(damaged['model']), packet_sha256=digest(packet))
            with self.assertRaises(ValueError):
                verify(damaged)

    def test_confidence_and_unsupported_adapters(self):
        value = infeasible()
        for confidence, expected in [('Unknown', 'Unavailable'), ('Fixed', 'FixedConditional')]:
            value['request']['confidence'] = confidence
            result = construct(value)
            self.assertEqual(result['source_confidence'], expected)
            verify(dict(**value, result=result))
        value['request'].update(confidence='Box', box=dict(c=[h(0)]*4, offset=[h(0)],
            row_lower=[h(0)], row_upper=[h(0)], lower=[h(0)]*4, upper=[h(0)]*4, coefficients=[]))
        result = construct(value)
        self.assertEqual(result['status'], 'Infeasible')
        self.assertEqual(result['source_confidence'], 'Unsupported')
        verify(dict(**value, result=result))
        value['request']['mapping'] = 'Scaled'
        result = construct(value)
        self.assertEqual(result['status'], 'Invalid')
        self.assertEqual(verify(dict(**value, result=result))['authority'], 'None')

    def test_singular_prefix_refusal_and_no_milp_authority(self):
        value = unbounded()
        value['model']['c'] = list(map(h, [0, 1, 0, 0]))
        result = construct(value)
        self.assertEqual(result['status'], 'Inconclusive')
        self.assertNotIn('certificate', result)
        self.assertGreater(result['ledger']['singular_attempts'], 0)
        value['model']['integrality'] = ['Continuous']*4
        self.assertEqual(construct(value)['status'], 'Invalid')

    def test_public_cli_roundtrip_and_stale_bindings(self):
        value = unbounded()
        scripts = pathlib.Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder)/'request.json'
            path.write_text(json.dumps(value))
            made = subprocess.run([sys.executable, str(scripts/'construct_status_certificate.py'), str(path)],
                                  capture_output=True, text=True, timeout=20)
            self.assertEqual(made.returncode, 0, made.stderr)
            value['result'] = json.loads(made.stdout)
            path.write_text(json.dumps(value))
            checked = subprocess.run([sys.executable, str(scripts/'verify_status_certificate.py'), str(path)],
                                     capture_output=True, text=True, timeout=20)
            self.assertEqual(checked.returncode, 0, checked.stderr)
            for section, key, changed in [('model', 'revision', 'stale'), ('model', 'offset', h(9)),
                                         ('request', 'mapping', 'Permuted'), ('request', 'confidence', 'Fixed'),
                                         ('result', 'scope', 'MILP'), ('result', 'status', 'Infeasible')]:
                damaged = copy.deepcopy(value)
                damaged[section][key] = changed
                with self.assertRaises(ValueError):
                    verify(damaged)


if __name__ == '__main__':
    unittest.main()
