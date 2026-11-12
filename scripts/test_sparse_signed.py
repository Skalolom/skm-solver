"""Agreed original-bit certificate and complete-evidence boundaries."""
import gzip
import json
import os
import unittest
from fractions import Fraction as Q
from evaluate_sparse_signed import audit, certificate, evaluate


class CertificateTests(unittest.TestCase):
    def test_invalid_signed_certificate(self):
        row = dict(inverse='0:0:3ff0000000000000', q='0', absolute='0', relative='0',
                   backward='0', signed='Supported', candidate='4000000000000000',
                   forward_limit='1e-10', backward_limit='1e-12')
        with self.assertRaises(AssertionError): certificate([{0:Q(1)}], [Q(1)], row, {})

    def test_missing_capture(self):
        with self.assertRaises(AssertionError): audit([])


@unittest.skipUnless(os.environ.get('SPARSE_SIGNED_EVIDENCE'), 'provide SPARSE_SIGNED_EVIDENCE')
class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = os.environ['SPARSE_SIGNED_EVIDENCE']
        with (gzip.open if p.endswith('.gz') else open)(p, 'rt') as f: cls.lines = list(f)

    def test_complete_capture(self): evaluate(self.lines)

    def test_valid_json_provenance_corruption(self):
        for prefix,field,value in [('METADATA ','binary_sha256','0'*64),
                                   ('METADATA ','source_sha256',{}),
                                   ('PROCESS_RESOURCE ','minor_faults',None)]:
            i = next(i for i,s in enumerate(self.lines) if s.startswith(prefix))
            row = json.loads(self.lines[i].split(' ',1)[1])
            if value is None: row.pop(field)
            else: row[field] = value
            changed = self.lines[:i]+[prefix+json.dumps(row)+'\n']+self.lines[i+1:]
            with self.subTest(field=field), self.assertRaises(AssertionError): audit(changed)

    def test_missing_duplicate_and_corrupted_records(self):
        for prefix in ('METADATA ', 'S_SESSION ', 'S_MATRIX ', 'S_REQUEST ', 'S_EVENT ',
                       'K_STUDY ', 'K_RESULT ', 'K_WORK ', 'K_STEP ', 'K_ATTEMPT ',
                       'K_REPLAY ', 'K_CASE ', 'K_CONTROL ', 'K_INVALID ', 'K_SUMMARY ', 'PROCESS_RESOURCE '):
            i = next(i for i,s in enumerate(self.lines) if s.startswith(prefix))
            for changed in (self.lines[:i]+self.lines[i+1:], self.lines+[self.lines[i]], self.lines[:i],
                            self.lines[:i]+[self.lines[i].rstrip()+' corrupt=true\n']+self.lines[i+1:]):
                with self.subTest(prefix=prefix), self.assertRaises(AssertionError): audit(changed)

    def test_exceeded_work_and_forged_answer(self):
        for field in ('proposal_terms', 'check_terms', 'residual_terms', 'entries', 'heap_peak', 'candidate', 'q'):
            i = next(i for i,s in enumerate(self.lines) if s.startswith('K_RESULT ') and 'signed=Supported' in s)
            value = '0000000000000000' if field == 'candidate' else '999999999999'
            line = ' '.join(f'{field}={value}' if w.startswith(field+'=') else w for w in self.lines[i].split())+'\n'
            with self.subTest(field=field), self.assertRaises(AssertionError): audit(self.lines[:i]+[line]+self.lines[i+1:])
            if field not in ('candidate','q'):
                with self.subTest(independent_budget=field), self.assertRaises(AssertionError):
                    audit(self.lines[:i]+[line]+self.lines[i+1:],freezing=True)


if __name__ == '__main__': unittest.main()
