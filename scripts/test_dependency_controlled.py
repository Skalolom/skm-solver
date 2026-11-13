"""Ticket-40 tests at the agreed supplied-bit certificate/evidence seams."""
import os
import unittest
from fractions import Fraction as Q
from evaluate_dependency_controlled import check_certificate, audit, evaluate


class CertificateTests(unittest.TestCase):
    def row(self):
        return dict(candidate='3ff0000000000000,4000000000000000', complete='true',
                    alpha='1', absolute='0', relative='0', backward='0',
                    signed='Supported', forward_limit='1e-10', backward_limit='1e-12')

    def test_signed_pairing_in_both_directions(self):
        # Exact solution [1,2] for a non-skew matrix with positive symmetric part.
        a = [{0:Q(2), 1:Q(1)}, {0:Q(-1), 1:Q(1)}]
        for matrix, rhs in [(a,[Q(4),Q(1)]),
                            ([{0:Q(2),1:Q(-1)},{0:Q(1),1:Q(1)}],[Q(0),Q(3)])]:
            check_certificate(matrix, rhs, self.row(), [Q(1),Q(2)])

    def test_false_energy_margin(self):
        row=self.row(); row['alpha']='2'
        with self.assertRaises(AssertionError):
            check_certificate([{0:Q(2),1:Q(1)},{0:Q(-1),1:Q(1)}],
                              [Q(4),Q(1)],row,[Q(1),Q(2)])

    def test_small_residual_cannot_authorize_false_bound(self):
        row=self.row(); row['candidate']='0000000000000000,0000000000000000'
        with self.assertRaises(AssertionError):
            check_certificate([{0:Q(1),1:Q(-1)}, {0:Q(-1),1:Q(1)+Q(1,2**48)}],
                              [Q(0),Q(1,2**48)],row,[Q(1),Q(1)])

    def test_missing_evidence(self):
        with self.assertRaises(AssertionError): audit([])


@unittest.skipUnless(os.environ.get('DEPENDENCY_EVIDENCE'), 'provide DEPENDENCY_EVIDENCE')
class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import lzma
        with lzma.open(os.environ['DEPENDENCY_EVIDENCE'],'rt') as f: cls.lines=list(f)

    def test_complete_actual_input_replay(self): evaluate(self.lines)

    def test_corruption_and_exceeded_budgets(self):
        for prefix,field in [('D_RESULT ','terms'),('D_RESULT ','heap_peak'),
                             ('K_WORK ','raw'),('K_WORK ','corrections'),('K_WORK ','refactors')]:
            # Change the additional nonnormal request in every round, so the
            # independent cap check is reached without an earlier historical
            # outcome or repeated-transcript mismatch masking the regression.
            changed=[]
            for line in self.lines:
                if line.startswith(prefix) and '/energy-nonnormal-n96:b0/' in line and ' op=1 ' in line:
                    line=' '.join(f'{field}=999999999999' if w.startswith(field+'=') else w
                                  for w in line.split())+'\n'
                changed.append(line)
            with self.subTest(prefix=prefix,field=field), self.assertRaises(AssertionError):
                audit(changed, integrity=False)
        for prefix in ('METADATA ', 'D_STUDY ', 'D_RESULT ', 'S_MATRIX ', 'S_REQUEST ',
                       'S_EVENT ', 'K_WORK ', 'K_STEP ', 'K_ATTEMPT ', 'S_END ', 'D_END ',
                       'PROCESS_RESOURCE '):
            i=next(i for i,s in enumerate(self.lines) if s.startswith(prefix))
            for changed in (self.lines[:i]+self.lines[i+1:], self.lines+[self.lines[i]],
                            self.lines[:i]):
                with self.subTest(prefix=prefix), self.assertRaises(AssertionError): audit(changed)

    def test_provenance_corruption(self):
        import json
        i=next(i for i,s in enumerate(self.lines) if s.startswith('METADATA '))
        for field,value in [('binary_sha256','0'*64),('source_sha256',{}),('dependency_packages',[])]:
            row=json.loads(self.lines[i].split(' ',1)[1]); row[field]=value
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit(self.lines[:i]+['METADATA '+json.dumps(row)+'\n']+self.lines[i+1:])

    def test_source_equivalent_revision_and_malformed_revision(self):
        import json
        i=next(i for i,s in enumerate(self.lines) if s.startswith('METADATA '))
        def changed(revision):
            row=json.loads(self.lines[i].split(' ',1)[1])
            head=next(c for c in row['commands'] if c['command']==['git','rev-parse','HEAD'])
            head['stdout']=revision
            return self.lines[:i]+['METADATA '+json.dumps(row)+'\n']+self.lines[i+1:]
        audit(changed('0'*40))
        for revision in ('', 'x'*40, '0'*39, '0'*40+'\nextra'):
            with self.subTest(revision=revision), self.assertRaises(AssertionError):
                audit(changed(revision))

    def test_mathematical_corruption_without_integrity_check(self):
        changed=[]
        for line in self.lines:
            if line.startswith('D_RESULT ') and 'connected-n128-w3-natural:b0/' in line and ' op=2 ' in line:
                line=' '.join('absolute=0' if w.startswith('absolute=') else w
                              for w in line.split())+'\n'
            changed.append(line)
        with self.assertRaisesRegex(AssertionError, 'false original-coordinate bound'):
            evaluate(changed, integrity=False)

    def test_false_baseline_bounds_without_integrity_check(self):
        changed=[]
        for line in self.lines:
            if line.startswith('S_REQUEST ') and '/energy-general-n17-w1:b0/' in line and ' op=1 ' in line:
                line=' '.join('bounds='+','.join(['0000000000000000']*17) if w.startswith('bounds=') else w
                              for w in line.split())+'\n'
            changed.append(line)
        with self.assertRaisesRegex(AssertionError, 'false baseline original-coordinate bound'):
            evaluate(changed, integrity=False)


if __name__ == '__main__': unittest.main()
