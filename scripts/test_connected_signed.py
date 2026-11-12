"""Agreed supplied-system certificate and evidence-evaluator seams."""
import copy
import gzip
import os
import unittest
from fractions import Fraction as Q
from evaluate_connected_signed import certificate, audit, evaluate


class CertificateTests(unittest.TestCase):
    def test_false_original_coordinate_bound(self):
        row = dict(factors='0:0:3ff0000000000000:3ff0000000000000', order='0',
                   enclosure='0000000000000000:0000000000000000', complete='true',
                   absolute='0', relative='0', backward='0', signed='Supported',
                   candidate='4000000000000000', forward_limit='1e-10', backward_limit='1e-12')
        with self.assertRaises(AssertionError): certificate([{0:Q(1)}], [Q(1)], row, {})

    def test_false_signed_factor_enclosure(self):
        row = dict(factors='0:0:4000000000000000:4000000000000000', order='0',
                   enclosure='0000000000000000:0000000000000000', complete='true',
                   absolute='0', relative='0', backward='0', signed='Supported',
                   candidate='3ff0000000000000', forward_limit='1e-10', backward_limit='1e-12')
        with self.assertRaises(AssertionError): certificate([{0:Q(1)}], [Q(1)], row, {})

    def test_missing_capture(self):
        with self.assertRaises(AssertionError): audit([])


@unittest.skipUnless(os.environ.get('CONNECTED_SIGNED_EVIDENCE'), 'provide CONNECTED_SIGNED_EVIDENCE')
class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = os.environ['CONNECTED_SIGNED_EVIDENCE']
        with (gzip.open if p.endswith('.gz') else open)(p, 'rt') as f: cls.lines=list(f)

    def test_complete_capture(self): evaluate(self.lines)

    def test_missing_duplicate_and_corrupted_records(self):
        for prefix in ('METADATA ', 'S_SESSION ', 'S_MATRIX ', 'S_REQUEST ', 'S_EVENT ',
                       'K_STUDY ', 'C_RESULT ', 'K_WORK ', 'K_STEP ', 'K_ATTEMPT ',
                       'K_REPLAY ', 'K_CASE ', 'K_CONTROL ', 'K_INVALID ', 'K_SUMMARY ', 'PROCESS_RESOURCE '):
            i=next(i for i,s in enumerate(self.lines) if s.startswith(prefix))
            for changed in (self.lines[:i]+self.lines[i+1:],self.lines+[self.lines[i]],self.lines[:i],
                            self.lines[:i]+[self.lines[i].rstrip()+' corrupt=true\n']+self.lines[i+1:]):
                with self.subTest(prefix=prefix), self.assertRaises(AssertionError): audit(changed)

    def test_provenance_corruption(self):
        import json
        for prefix,field,value in [('METADATA ','binary_sha256','0'*64),
                                   ('METADATA ','source_sha256',{}),
                                   ('PROCESS_RESOURCE ','minor_faults',None)]:
            i=next(i for i,s in enumerate(self.lines) if s.startswith(prefix))
            row=json.loads(self.lines[i].split(' ',1)[1])
            if value is None: row.pop(field)
            else: row[field]=value
            changed=self.lines[:i]+[prefix+json.dumps(row)+'\n']+self.lines[i+1:]
            with self.subTest(field=field), self.assertRaises(AssertionError): audit(changed)

    def test_exceeded_budget_without_transcript(self):
        for prefix, fields in [('C_RESULT ',('terms','fill','heap_peak')),('K_WORK ',('raw','corrections','refactors'))]:
            i=next(i for i,s in enumerate(self.lines) if s.startswith(prefix))
            for field in fields:
                line=' '.join(f'{field}=999999999999' if w.startswith(field+'=') else w for w in self.lines[i].split())+'\n'
                with self.subTest(field=field), self.assertRaises(AssertionError):
                    audit(self.lines[:i]+[line]+self.lines[i+1:],freezing=True)


if __name__ == '__main__': unittest.main()
