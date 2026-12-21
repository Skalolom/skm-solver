"""Regression checks at the historical source and evidence validation boundary."""
import hashlib
import io
import json
import lzma
import subprocess
import tempfile
import unittest
from pathlib import Path

from historical_evidence import source_snapshot, verified_inventory, verify_digest, verify_files
from run_signed_sparse_action import ROOT, index_records, supplied_inputs


class SignedSparseActionArchiveTests(unittest.TestCase):
    def test_published_results_match_recorded_sources_and_supplied_inputs(self):
        directory = ROOT / 'docs/benchmarks'
        inventory = verified_inventory(
            directory / 'signed-sparse-action-inventory-v1.json',
            '240b0552c91bdcb489731f0b85dcbe4290da7b7d0b8dfc3709d619b92f052d30',
        )
        # Ticket 52 published the recorder and tests after its review base.
        source_snapshot(ROOT, 'f1da87dcb9eb96daaac4c85098f65c149cfa8d73',
                        inventory['provenance']['source_sha256'])
        verify_files(ROOT, inventory['artifact_sha256'])
        path = directory / 'signed-sparse-action-v1-2026-11-14.jsonl.xz'
        decoded = lzma.decompress(path.read_bytes())
        verify_digest(str(path), decoded, inventory['decoded_capture_sha256'])
        inputs, _ = supplied_inputs()
        expected = {(r['cohort'], r['case'], r['op']): r['input_sha256'] for r in inputs}
        stream = io.BytesIO(decoded)
        self.assertEqual(json.loads(next(stream)), {'metadata': inventory['provenance']})
        records = (json.loads(next(stream)) for _ in range(inventory['summary']['records']))
        index_records(records, expected)
        self.assertEqual(json.loads(next(stream)), {'summary': inventory['summary']})
        self.assertFalse(stream.read())


class HistoricalEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, text=True).strip()

    def test_source_changes_in_a_snapshot_fail_even_when_the_checkout_matches(self):
        self.git('init', '--quiet')
        pins = {}
        for name in ('src/main.rs', 'scripts/check.py', 'Cargo.toml', 'Cargo.lock'):
            path = self.root / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(b'original\n')
            pins[name] = hashlib.sha256(b'original\n').hexdigest()
        self.git('add', '.')
        original = self.git('write-tree')
        main = self.root / 'src/main.rs'
        main.write_bytes(b'changed')
        self.git('add', 'src/main.rs')
        changed = self.git('write-tree')
        # A checkout filter must not change the bytes compared with the pins.
        self.git('config', 'core.autocrlf', 'true')
        self.assertEqual(source_snapshot(self.root, original, pins)['src/main.rs'], b'original\n')
        main.write_bytes(b'original\n')
        with self.assertRaisesRegex(AssertionError, f'{changed}:src/main.rs: SHA-256 mismatch'):
            source_snapshot(self.root, changed, pins)

    def test_missing_revision_identifies_the_required_snapshot(self):
        self.git('init', '--quiet')
        revision = '0' * 40
        with self.assertRaisesRegex(AssertionError, f'{revision}.*full Git checkout'):
            source_snapshot(self.root, revision, {'src/main.rs': '0' * 64})

    def test_corrupt_or_missing_evidence_identifies_the_local_file(self):
        path = self.root / 'capture.xz'
        pins = {path.name: hashlib.sha256(b'original').hexdigest()}
        path.write_bytes(b'corrupt')
        with self.assertRaisesRegex(AssertionError, 'capture.xz: SHA-256 mismatch'):
            verify_files(self.root, pins)
        path.unlink()
        with self.assertRaisesRegex(AssertionError, 'missing required evidence.*capture.xz'):
            verify_files(self.root, pins)
