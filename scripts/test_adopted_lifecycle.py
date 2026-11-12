"""Agreed ticket-27 emitted-evidence boundary."""
import unittest
import gzip
import json
import os
from evaluate_adopted_lifecycle import audit, evaluate, mapping_audit
from evaluate_revised_lifecycle import ProofAudit, confidence_audit
from evaluate_tiny_rhs import check_trace
from evaluate_sparse_safeguards import fields


class InventoryTests(unittest.TestCase):
    def test_missing_capture_is_rejected(self):
        with self.assertRaises(AssertionError):
            audit([])

    def test_shared_checking_budget_includes_rigorous_defects_and_failed_work(self):
        from evaluate_adopted_lifecycle import checking_bounds
        messages = ['primary succeeded']*2 + ['witness failed: unavailable']*5 + ['enclosure candidate values=none']*5
        event = dict(raw='7', corrections='3', mapping_checks='7')
        bounds = checking_bounds(messages,event,3,True)
        self.assertEqual(bounds['ordinary_residuals'],12)
        self.assertEqual(bounds['rigorous_defects'],10)
        self.assertEqual(bounds['residuals'],22)
        self.assertEqual(bounds['coefficient_passes'],39)
        with self.assertRaises(AssertionError):
            checking_bounds(messages+['enclosure candidate values=none'],event,3,True)


@unittest.skipUnless(os.environ.get('ADOPTED_EVIDENCE'), 'provide ADOPTED_EVIDENCE')
class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = os.environ['ADOPTED_EVIDENCE']
        with (gzip.open if path.endswith('.gz') else open)(path,'rt') as source:
            cls.lines = list(source)

    def test_complete_capture(self):
        evaluate(self.lines)

    def test_missing_duplicate_and_truncated_evidence(self):
        for prefix in ['METADATA ', 'PROCESS_RESOURCE ', 'S_STUDY ', 'S_SUMMARY ', 'S_EVENT ',
                       'S_REQUEST ', 'S_MATRIX ', 'S_COLUMN ', 'S_DETAIL ', 'S_STEP ', 'S_END ', 'S_PAIR ', 'P_STORAGE ']:
            i = next(i for i,line in enumerate(self.lines) if line.startswith(prefix))
            for changed in [self.lines[:i]+self.lines[i+1:], self.lines+[self.lines[i]], self.lines[:i]]:
                with self.subTest(prefix=prefix), self.assertRaises(AssertionError):
                    audit(changed)

    def test_corrupted_work_state_certificates_and_enclosures(self):
        for prefix,field,value in [
            ('S_EVENT ','raw','8'), ('S_EVENT ','corrections','4'), ('S_EVENT ','refactors','2'),
            ('S_EVENT ','checks','133'), ('S_EVENT ','after','7'), ('S_EVENT ','order','0,1'),
            ('S_EVENT ','proof_columns','0000000000000000,0000000000000000'),
            ('S_REQUEST ','bounds','0000000000000000,0000000000000000'),
            ('S_REQUEST ','beta','0'), ('P_STORAGE ','eta_entries','999')]:
            i = next(i for i,line in enumerate(self.lines) if line.startswith(prefix) and '/order-change/Revised/Combined ' in line)
            changed = self.lines.copy()
            changed[i] = ' '.join(f'{field}={value}' if w.startswith(field+'=') else w for w in changed[i].split())+'\n'
            with self.subTest(field=field), self.assertRaises(AssertionError):
                audit(changed)

    def records(self, case):
        name = f'r0/{case}/Revised/Combined'; session = None; matrices = {}; events = {}; requests = {}; details = {}
        for line in self.lines:
            if not line.startswith('S_') or f'case={name} ' not in line: continue
            prefix = line.split(' ',1)[0]; row = fields(line)
            if prefix == 'S_SESSION': session = row
            if prefix == 'S_MATRIX': matrices[int(row['revision'])] = row
            if prefix == 'S_EVENT': events[int(row['op'])] = row
            if prefix == 'S_REQUEST': requests[int(row['op'])] = row
            if prefix == 'S_DETAIL': details.setdefault(int(row['op']),[]).append(json.loads(line.split(' error=',1)[1]))
        return session,matrices,events,requests,details

    def test_wrong_basis_certificate_fails_independent_mathematics(self):
        s,matrices,events,requests,_ = self.records('order-change')
        op = next(op for op,r in requests.items() if events[op]['revision'] == '0' and r['direction'] == 'Normal')
        e,r = events[op],requests[op]; m = matrices[0]
        ProofAudit(m,e,s).nominal(r,e,s)
        wrong = dict(e,order='0,1')
        with self.assertRaises(AssertionError): ProofAudit(m,wrong,s).nominal(r,wrong,s)

    def test_invalid_enclosures_fail_independent_mathematics(self):
        s,matrices,events,requests,details = self.records('tiny-rows-b3')
        op = next(op for op,r in requests.items() if r['rhs'] == '0000000000000001,3ff0000000000000' and r['declaration'] == 'Fixed')
        e,r = events[op],requests[op]; p = ProofAudit(matrices[int(e['revision'])],e,s)
        p.nominal(r,e,s); confidence_audit(p,r,True)
        messages = details[op]
        check_trace(p,messages,r['direction'],e,dict(s,rhs=r['rhs']))
        for field,value in [('values','3ff0000000000000,3ff0000000000000'), ('bounds','0000000000000000,0000000000000000'), ('relative_upper','0')]:
            with self.subTest(field=field), self.assertRaises(AssertionError):
                p.nominal(dict(r,**{field:value}),e,s)
        altered = [m.split(' residual=')[0] if m.startswith('enclosure candidate ') else m for m in messages]
        with self.assertRaises(AssertionError): check_trace(p,altered,r['direction'],e,dict(s,rhs=r['rhs']))
        altered = [m.replace('mapped=0000000000000000','mapped=3ff0000000000000') if m.startswith('primary RHS rounded ') else m for m in messages]
        with self.assertRaises(AssertionError): mapping_audit(altered,r,e,s)


if __name__ == '__main__':
    unittest.main()
