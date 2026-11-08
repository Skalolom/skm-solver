"""Behavioral checks at the offline conditioning-evaluation seam."""
import json
import os
from pathlib import Path
import unittest

from evaluate_conditioning_challenge import classify_gate, evaluate, load


class ConditioningEvaluationTests(unittest.TestCase):
    def test_accurate_answer_does_not_erase_missed_conditioning_gate(self):
        self.assertEqual(classify_gate(True, (500_000, 2)), "MissedGate")
        self.assertEqual(classify_gate(False, (500_000, 2)), "CorrectRejection")
        self.assertEqual(classify_gate(False, (2, 2)), "ConservativeRejection")
        self.assertEqual(classify_gate(True, (2, 2)), "Agreement")
        self.assertEqual(classify_gate(False, None), "NoOrdinaryReference")


@unittest.skipUnless(os.environ.get("CONDITIONING_EVIDENCE"), "provide CONDITIONING_EVIDENCE raw capture")
class CorpusEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = load(os.environ["CONDITIONING_EVIDENCE"])

    def evaluate(self, lines):
        return evaluate(lines, output=lambda _: None, check_sources=False)

    def test_complete_corpus_preserves_findings_and_zero_categories(self):
        result = self.evaluate(self.lines)
        self.assertEqual(result["gates"]["Operational:MissedGate"], 1)
        self.assertEqual(result["answers"]["Operational:Inaccurate"], 0)
        self.assertEqual(result["reference_unavailable"], 0)
        self.assertEqual(result["reference_unreliable"], 0)
        self.assertEqual(result["findings"], [{"case": "signed-dense-n12-p350-s0", "mode": "Operational", "finding": "MissedGate"}])

    def test_unresolved_fixtures_preserve_the_exposing_families(self):
        fixture_path = Path(__file__).resolve().parents[1]/"docs/benchmarks/independent-conditioning-fixtures-v1.json"
        fixtures = json.loads(fixture_path.read_text())["fixtures"]
        matrices = {line.split("case=", 1)[1].split()[0]: line for line in self.lines if line.startswith("MATRIX ")}
        for fixture in fixtures:
            self.assertIn("entries="+fixture["entries"], matrices[fixture["case"]])
            self.assertTrue(fixture["events"] and fixture["requests"])


    def test_missing_evidence_is_rejected(self):
        for prefix in ["MATRIX", "EVENT", "REQUEST", "SEARCH", "STUDY", "SUMMARY", "METADATA", "PROCESS_RESOURCE"]:
            with self.subTest(prefix=prefix):
                index = next(i for i, line in enumerate(self.lines) if line.startswith(prefix+" "))
                with self.assertRaises(AssertionError):
                    self.evaluate(self.lines[:index]+self.lines[index+1:])

    def test_missing_family_and_duplicate_operation_are_rejected(self):
        with self.assertRaises(AssertionError):
            self.evaluate([line for line in self.lines if "case=hilbert-" not in line])
        event = next(line for line in self.lines if line.startswith("EVENT "))
        with self.assertRaises(AssertionError):
            self.evaluate(self.lines+[event])

    def test_incomplete_source_provenance_is_rejected(self):
        index = next(i for i, line in enumerate(self.lines) if line.startswith("METADATA "))
        metadata = json.loads(self.lines[index][len("METADATA "):])
        del metadata["source_sha256"]["src/simplex/basis_probe.rs"]
        with self.assertRaises(AssertionError):
            self.evaluate(self.lines[:index]+["METADATA "+json.dumps(metadata)+"\n"]+self.lines[index+1:])

    def test_inaccurate_returned_answer_remains_a_finding(self):
        index = next(i for i, line in enumerate(self.lines) if line.startswith("REQUEST ") and "values=none" not in line)
        row = self.lines[index].split()
        encoded = next(item.split("=", 1)[1] for item in row if item.startswith("values="))
        row = ["values="+",".join(["0000000000000000"]*len(encoded.split(","))) if item.startswith("values=") else item for item in row]
        result = self.evaluate(self.lines[:index]+[" ".join(row)+"\n"]+self.lines[index+1:])
        self.assertTrue(any(f["finding"] == "Inaccurate" for f in result["findings"]))

    def test_work_and_policy_changes_are_rejected(self):
        index = next(i for i, line in enumerate(self.lines) if line.startswith("EVENT ") and "mode=Operational" in line)
        for changed in ["raw=71", "exhaustive=1", "corrections=4", "refactors=2"]:
            with self.subTest(changed=changed):
                field = changed.split("=")[0]
                row = self.lines[index].split()
                row = [changed if item.startswith(field+"=") else item for item in row]
                lines = self.lines[:index]+[" ".join(row)+"\n"]+self.lines[index+1:]
                with self.assertRaises(AssertionError): self.evaluate(lines)
        with self.assertRaises(AssertionError):
            self.evaluate([line.replace("cap=8", "cap=16") if line.startswith("STUDY ") else line for line in self.lines])


if __name__ == "__main__":
    unittest.main()
