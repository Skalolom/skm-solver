"""Worked original LPs through the previously agreed model-in/result-out seam."""
import copy
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from construct_bounded_certificate import construct
from verify_bounded_certificate import verify


def h(value):
    return float(value).hex()


def example():
    # min x+z-w+5; 1<=3x+z+f<=6, z>=0, f=2, w<=4.
    # z=0, f=2, w=4, x=-1/3 gives 2/3. Substitution gives the
    # independent lower bound 2/3+(2/3)z+(4-w), so this is optimal.
    return dict(model=dict(revision='worked-1', sense='min', offset=h(5),
        c=list(map(h, [1, 1, 0, -1])),
        rows=[dict(a=[[0, h(3)], [1, h(1)], [2, h(1)]], lower=h(1), upper=h(6))],
        bounds=[[None, None], [h(0), None], [h(2), h(2)], [None, h(4)]]),
        request=dict(claim='Optimal', confidence='Unknown', mapping='Original'))


class BoundedCertificateTests(unittest.TestCase):
    def test_nondyadic_two_sided_and_mixed_bounds(self):
        value = example()
        result = construct(value)
        self.assertEqual(result['status'], 'Optimal')
        self.assertEqual(result['lower'], '2/3')
        self.assertEqual(result['certificate']['packet']['x'], ['-1/3', '0', '2', '4'])
        self.assertEqual(verify(dict(**value, result=result))['gap'], '0')

    def test_mathematically_equal_signed_zero_bound(self):
        value = example()
        value['model']['bounds'][1] = [h(-0.), h(0.)]
        result = construct(value)
        self.assertEqual(result['status'], 'Optimal')
        self.assertEqual(result['lower'], '2/3')

    def test_positive_gap_max_restoration_and_bad_primal(self):
        for sense in ('min', 'max'):
            value = example()
            value['request'].update(claim='Gap', gap_limit='1/3',
                                    primal_candidate=list(map(h, [0, 0, 2, 4])))
            if sense == 'max':
                value['model'].update(sense='max', c=list(map(h, [-1, -1, 0, 1])), offset=h(-5))
            result = construct(value)
            self.assertEqual(result['status'], 'Gap')
            self.assertEqual(result['gap'], '1/3')
            self.assertEqual((result['lower'], result['upper']),
                             ('2/3', '1') if sense == 'min' else ('-1', '-2/3'))
            verify(dict(**value, result=result))
        value = example()
        value['request'].update(claim='Gap', gap_limit='100',
                                primal_candidate=list(map(h, [-.5, 0, 2, 4])))
        result = construct(value)
        self.assertEqual(result['status'], 'Inconclusive')
        self.assertIsNone(result['gap'])
        self.assertIsNone(result['upper'])
        self.assertEqual(result['lower'], '2/3')
        verify(dict(**value, result=result))

    def test_shared_budget_exact_and_one_short(self):
        value = example()
        result = construct(value)
        steps = result['ledger']['steps']
        self.assertEqual(construct(value, steps=steps)['status'], 'Optimal')
        refused = construct(value, steps=steps-1)
        self.assertEqual(refused['status'], 'ResourceLimit')
        self.assertIsNone(refused['gap'])
        self.assertNotIn('certificate', refused)

    def test_original_bindings_and_false_bounds_rejected(self):
        value = example()
        value['result'] = construct(value)
        for section, key, replacement in [
            ('model', 'offset', h(9)), ('model', 'revision', 'stale'),
            ('request', 'mapping', 'Scaled'), ('request', 'confidence', 'Fixed'),
            ('result', 'lower', '3/4'), ('result', 'upper', None),
            ('result', 'gap', '-1'), ('result', 'status', 'Unbounded'),
            ('result', 'source_confidence', 'WholeBox')]:
            damaged = copy.deepcopy(value)
            damaged[section][key] = replacement
            with self.assertRaises((ValueError, KeyError)):
                verify(damaged)

    def test_free_stationarity_residual_cannot_create_bound(self):
        value = example()
        value['result'] = construct(value)
        # Perturb only the objective of a free variable by one ulp, then rebind
        # all hashes. A stale exact dual is invalid even at a tiny residual.
        from verify_certified_gap import digest
        value['model']['c'][0] = h(1+2**-52)
        r = value['result']
        r['model_sha256'] = digest(value['model'])
        p = r['certificate']['packet']
        p['model_sha256'] = digest(value['model'])
        nr = r['certificate']['normalized_result']
        nr.update(model_sha256=digest(value['model']), packet_sha256=digest(p))
        with self.assertRaises(ValueError):
            verify(value)

    def test_subnormal_degenerate_and_near_singular(self):
        value = example()
        t = float.fromhex('0x0.0000000000001p-1022')
        value['model'].update(c=[h(t)], offset=h(0), bounds=[[None, None]],
            rows=[dict(a=[[0, h(3*t)]], lower=h(t), upper=h(2*t))])
        result = construct(value)
        self.assertEqual(result['status'], 'Optimal')
        self.assertEqual(result['certificate']['packet']['x'], ['1/3'])
        verify(dict(**value, result=result))
        value = example()
        value['model']['rows'] *= 2
        self.assertEqual(construct(value)['lower'], '2/3')
        value['model'].update(c=[h(1), h(0)], offset=h(0), bounds=[[None, None]]*2,
            rows=[dict(a=[[0, h(1)], [1, h(1)]], lower=h(1), upper=h(1)),
                  dict(a=[[0, h(1)], [1, h(1+2**-45)]], lower=h(1), upper=h(1))])
        result = construct(value)
        self.assertEqual(result['status'], 'Inconclusive')
        self.assertIsNone(result['lower'])
        self.assertGreater(result['ledger']['numerical_solves'], 0)

    def test_public_cli_roundtrip(self):
        root = pathlib.Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder)/'input.json'
            value = example()
            path.write_text(json.dumps(value))
            process = subprocess.run([sys.executable, str(root/'construct_bounded_certificate.py'), str(path)],
                                     capture_output=True, text=True, timeout=20)
            self.assertEqual(process.returncode, 0, process.stderr)
            value['result'] = json.loads(process.stdout)
            path.write_text(json.dumps(value))
            process = subprocess.run([sys.executable, str(root/'verify_bounded_certificate.py'), str(path)],
                                     capture_output=True, text=True, timeout=20)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual(json.loads(process.stdout)['lower'], '2/3')

    def test_unsupported_adapter_refuses_without_authority(self):
        value = example()
        value['request']['mapping'] = 'Scaled'
        result = construct(value)
        self.assertEqual(result['status'], 'Invalid')
        self.assertEqual(verify(dict(**value, result=result))['authority'], 'None')

    def test_discarded_exact_candidate_consumes_shared_work(self):
        value = example()
        value['model'].update(c=[h(1)], offset=h(0), bounds=[[h(1+2**-40), None]],
            rows=[dict(a=[[0, h(1)]], lower=h(1), upper=h(2))])
        result = construct(value)
        self.assertEqual(result['status'], 'Optimal')
        self.assertEqual(result['lower'], '1099511627777/1099511627776')
        self.assertEqual(result['ledger']['reconstructions'], 2)
        self.assertEqual(construct(value, steps=result['ledger']['steps']-1)['status'], 'ResourceLimit')
        verify(dict(**value, result=result))

    def test_box_storage_shares_constructor_payload_cap(self):
        value = example()
        n, rows = 8, 24
        value['model'].update(c=[h(0)]*n, offset=h(0), bounds=[[h(0), h(0)]]*n,
            rows=[dict(a=[], lower=None, upper=None) for _ in range(rows)])
        value['request'].update(confidence='Box', box=dict(c=[h(0)]*n, offset=[h(0)],
            row_lower=[h(0)]*rows, row_upper=[h(0)]*rows, lower=[h(0)]*n, upper=[h(0)]*n,
            coefficients=[[i, j, h(0)] for i in range(rows) for j in range(n)]))
        empty = copy.deepcopy(value)
        empty['request']['box']['coefficients'] = []
        admitted = construct(empty)
        self.assertEqual(admitted['status'], 'Optimal')
        self.assertLessEqual(admitted['ledger']['logical_payload_bytes'], 32*1024**2)
        result = construct(value)
        self.assertEqual(result['status'], 'ResourceLimit')
        self.assertIn('logical payload', result['reason'])
        self.assertIsNone(result['gap'])


if __name__ == '__main__':
    unittest.main()
