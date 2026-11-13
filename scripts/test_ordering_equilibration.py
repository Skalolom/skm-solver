"""Tests at the agreed supplied-bit mapping/certificate and evidence seams."""
import unittest
from fractions import Fraction as Q
from evaluate_ordering_equilibration import check_mapping
from run_dependency_controlled import bits

class MappingTests(unittest.TestCase):
    def row(self):
        return dict(permutation='1,0', rows=bits([0.125,2.]), columns=bits([1.,1.]),
                    alpha='1',absolute='1e-14',relative='1e-14',backward='1e-14',status='Supported')

    def test_original_coordinates_both_directions(self):
        a=[{1:Q(8)},{0:Q(1,2)}]
        for direction,b in [('Normal',[Q(16),Q(1,2)]),('Transpose',[Q(1),Q(8)])]:
            check_mapping(a,b,[Q(1),Q(2)],[Q(1),Q(2)],direction,self.row(),(1e-10,1e-12),1)

    def test_false_bound_and_mapping(self):
        for field,value in [('alpha','2'),('permutation','0,1'),('rows',bits([0.25,2.])),('absolute','0')]:
            row=self.row(); row[field]=value
            with self.subTest(field=field), self.assertRaises(AssertionError):
                check_mapping([{1:Q(8)},{0:Q(1,2)}],[Q(16),Q(1,2)],
                              [Q(1),Q(2)+Q(1,2**50)],[Q(1),Q(2)],'Normal',row,(1e-10,1e-12),1)

    def test_wrong_direction(self):
        with self.assertRaises(AssertionError):
            check_mapping([{1:Q(8)},{0:Q(1,2)}],[Q(16),Q(1,2)],
                          [Q(1),Q(2)],[Q(1),Q(2)],'Transpose',self.row(),(1e-10,1e-12),1)


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import lzma
        from evaluate_ordering_equilibration import ROOT, audit
        with lzma.open(ROOT/'docs/benchmarks/ordering-equilibration-v1-2026-11-13.txt.xz', 'rt') as source:
            cls.lines = list(source)
        cls.data, _, _ = audit(cls.lines)

    def test_missing_duplicate_and_truncated_records(self):
        from evaluate_ordering_equilibration import audit_orderings
        i = next(i for i, line in enumerate(self.lines) if line.startswith('O_PROPOSAL '))
        for changed in (self.lines[:i]+self.lines[i+1:], self.lines+[self.lines[i]], self.lines[:i]):
            with self.assertRaises(AssertionError):
                audit_orderings(self.data, changed)

    def test_work_fill_storage_and_direction_corruption(self):
        from evaluate_ordering_equilibration import audit_orderings
        for field, value in [('terms','0'), ('fill','0'), ('heap_limit','0'),
                             ('attempts','3'), ('direction','Transpose')]:
            changed = []
            # Change each repeated copy, reaching the independent invariant
            # instead of stopping at repeated-round equality first.
            for line in self.lines:
                if line.startswith('O_PROPOSAL ') and '/energy-general-n17-w1:b0/' in line and ' op=1 ' in line:
                    line = ' '.join(f'{field}={value}' if w.startswith(field+'=') else w for w in line.split())+'\n'
                changed.append(line)
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit_orderings(self.data, changed)

    def test_actual_supplied_bound_corruption(self):
        from evaluate_ordering_equilibration import check_mapping, prior, sparse, directed, vector, apply_factors
        key = next(k for k in self.data['D_RESULT'] if k[0].startswith('r1/energy-general-n17-w1:b0/') and k[1] == 1)
        row = next(__import__('evaluate_sparse_safeguards').fields(line) for line in self.lines
                   if line.startswith('O_PROPOSAL ') and f'case={key[0]} ' in line and ' op=1 index=0 ' in line)
        a = sparse(self.data['S_MATRIX'][key[0]])
        request = self.data['S_REQUEST'][key]
        b, x = vector(request['rhs']), vector(self.data['D_RESULT'][key]['candidate'])
        point = apply_factors(*prior.reference_factors(directed(a, request['direction'])), b)
        check_mapping(a,b,x,point,request['direction'],row,(1e-10,1e-12),0)
        for field, value in [('absolute','0'), ('alpha','1e100'), ('rows',bits([1.]*17))]:
            changed = dict(row); changed[field] = value
            with self.subTest(field=field), self.assertRaises(AssertionError):
                check_mapping(a,b,x,point,request['direction'],changed,(1e-10,1e-12),0)

    def test_transcript_and_provenance_corruption(self):
        import json
        from evaluate_ordering_equilibration import audit_provenance
        i = next(i for i,line in enumerate(self.lines) if line.startswith('METADATA '))
        for field, value in [('binary_sha256','0'*64), ('source_sha256',{}), ('dependency_packages',[])]:
            row = json.loads(self.lines[i].split(' ',1)[1]); row[field] = value
            changed = self.lines[:i]+['METADATA '+json.dumps(row)+'\n']+self.lines[i+1:]
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit_provenance(changed)
        j = next(i for i,line in enumerate(self.lines) if line.startswith('O_PROPOSAL '))
        with self.assertRaises(AssertionError):
            audit_provenance(self.lines[:j]+self.lines[j+1:])

if __name__ == '__main__':
    unittest.main()
