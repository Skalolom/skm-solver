"""Behavior at the agreed offline reference and corpus CLI boundaries."""
import struct
import unittest
import copy
import pathlib
import subprocess
import sys
import os

from evaluate_declined_references import reference_request, build_corpus, verify_corpus


def bits(values):
    return ','.join(struct.pack('>d', x).hex() for x in values)


def request(direction='Normal'):
    return dict(n=2, matrix=bits([2., 1., -1., 3.]), rhs=bits([1., 2.]),
                direction=direction, rows=bits([1., 1.]), columns=bits([1., 1.]),
                revision='0', order='none', basis='worked-example',
                candidate=bits([1./7., 5./7.]), known='none',
                outcome='Unsupported', forward_limit='1e-10', backward_limit='1e-12')


class ReferenceTests(unittest.TestCase):
    def test_declined_candidate_is_checked_against_exact_supplied_system(self):
        result = reference_request(request())
        self.assertEqual(result['reference']['point'], ['1/7', '5/7'])
        self.assertEqual(result['reference']['kind'], 'ExactRational')
        self.assertEqual(result['metrics']['accuracy'], 'Accurate')
        self.assertIsNone(result['metrics']['generating_error'])
        self.assertIsNone(result['metrics']['rhs_generation_error'])

    def test_nonfinite_candidate_has_its_own_category(self):
        original = request()
        original['candidate'] = bits([float('inf'), 0.])
        result = reference_request(original)
        self.assertEqual(result['reference']['kind'], 'ExactRational')
        self.assertEqual(result['metrics']['accuracy'], 'NonfiniteCandidate')

    def test_transpose_uses_the_transposed_original_equations(self):
        result = reference_request(request('Transpose'))
        self.assertEqual(result['reference']['point'], ['5/7', '3/7'])
        self.assertEqual(result['metrics']['accuracy'], 'Inaccurate')

    def test_no_candidate_stays_an_unavailable_answer(self):
        original = dict(request(), candidate='none', outcome='Unavailable')
        result = reference_request(original)
        self.assertEqual(result['reference']['kind'], 'ExactRational')
        self.assertEqual(result['metrics']['accuracy'], 'UnavailableAnswer')
        self.assertIsNone(result['metrics']['supplied_error'])
        self.assertIsNone(result['metrics']['backward_error'])

    def test_reference_cache_rejects_wrong_bits_direction_and_context(self):
        original = request()
        reference = reference_request(original)['reference']
        for field, value in [('matrix', bits([2., 1., -1., 3.0000000000000004])),
                             ('rhs', bits([1., 2.0000000000000004])),
                             ('direction', 'Transpose'), ('rows', bits([1., 2.])),
                             ('columns', bits([2., 1.])), ('order', '1,0'),
                             ('revision', '1'), ('basis', 'different-basis')]:
            with self.subTest(field=field), self.assertRaisesRegex(AssertionError, 'wrong-system'):
                reference_request(dict(original, **{field: value}), reference)

    def test_altered_point_and_invalid_enclosure_are_rejected(self):
        original = request()
        reference = reference_request(original)['reference']
        changed = copy.deepcopy(reference)
        changed['point'][0] = '0'
        with self.assertRaisesRegex(AssertionError, 'point reference'):
            reference_request(original, changed)
        for invalid in ({'radius': '-1'}, {'radius': '1'}, {'lower': ['0'], 'upper': ['1']}, {'radius': 'NaN'}):
            changed = copy.deepcopy(reference)
            changed['enclosure'] = invalid
            with self.assertRaisesRegex(AssertionError, 'enclosure'):
                reference_request(original, changed)
        changed = copy.deepcopy(reference)
        changed['uniqueness']['rank'] = 1
        with self.assertRaises(AssertionError):
            reference_request(original, changed)

    def test_singular_outside_f64_and_nonfinite_remain_distinct(self):
        original = dict(request(), matrix=bits([1., 2., 2., 4.]), candidate='none')
        result = reference_request(original)
        self.assertEqual(result['reference']['kind'], 'Singular')
        self.assertEqual(result['metrics']['accuracy'], 'UnavailableAnswer')
        original = dict(request(), n=1, matrix=bits([2.**-1074]), rhs=bits([1.]), candidate='none')
        result = reference_request(original)
        self.assertEqual(result['reference']['kind'], 'OutsideF64')
        self.assertEqual(result['metrics']['accuracy'], 'UnavailableAnswer')
        original = dict(request(), matrix=bits([float('nan'), 0., 0., 1.]), candidate='none')
        self.assertEqual(reference_request(original)['reference']['kind'], 'NonfiniteInput')

    def test_supplied_error_and_rhs_generation_error_use_different_references(self):
        original = dict(request(), n=1, matrix=bits([3.]), rhs=bits([1.]),
                        known=bits([1./3.]), candidate=bits([1./3.]))
        result = reference_request(original)
        self.assertEqual(result['reference']['point'], ['1/3'])
        self.assertEqual(result['metrics']['supplied_error'], '1/54043195528445952')
        self.assertEqual(result['metrics']['rhs_generation_error'], '1/54043195528445952')
        self.assertEqual(result['metrics']['generating_error'], '0')
        self.assertEqual(result['metrics']['rhs_generation_residual'], '1/18014398509481984')

    def test_resource_limited_reference_is_indeterminate(self):
        n = 129
        original = dict(request(), n=n, matrix=bits([float(i == j) for i in range(n) for j in range(n)]),
                        rhs=bits([1.]*n), candidate=bits([1.]*n))
        result = reference_request(original)
        self.assertEqual(result['reference']['kind'], 'UnavailableReference')
        self.assertIn('dimension', result['reference']['reason'])
        self.assertEqual(result['metrics']['accuracy'], 'Indeterminate')
        self.assertIsNone(result['metrics']['supplied_error'])


class CorpusTests(unittest.TestCase):
    def test_cli_rejects_disabled_evidence_checks(self):
        result = subprocess.run([sys.executable, '-O', str(pathlib.Path(__file__).with_name('evaluate_declined_references.py')), '--help'],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('without -O', result.stderr)

    def test_cli_exposes_build_and_verify(self):
        result = subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name('evaluate_declined_references.py')), '--help'],
                                capture_output=True, text=True, check=True)
        self.assertIn('build', result.stdout)
        self.assertIn('verify', result.stdout)

    def test_complete_corpus_rejects_missing_entries_and_altered_results(self):
        original = dict(request(), id='worked-example/Normal')
        corpus = build_corpus([original])
        self.assertEqual(verify_corpus(corpus, [original])['requests'], 1)
        for field in ('requests', 'references'):
            damaged = copy.deepcopy(corpus)
            damaged[field].clear()
            with self.assertRaises(AssertionError):
                verify_corpus(damaged, [original])
        damaged = copy.deepcopy(corpus)
        damaged['requests'][0]['metrics']['accuracy'] = 'Inaccurate'
        with self.assertRaises(AssertionError):
            verify_corpus(damaged, [original])

    @unittest.skipUnless(os.environ.get('DECLINED_REFERENCE_CORPUS'), 'provide DECLINED_REFERENCE_CORPUS for full retained-capture CLI verification')
    def test_cli_verifies_the_published_corpus_against_retained_captures(self):
        result = subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name('evaluate_declined_references.py')),
                                 'verify', os.environ['DECLINED_REFERENCE_CORPUS']],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"requests": 3524', result.stdout)


if __name__ == '__main__':
    unittest.main()
