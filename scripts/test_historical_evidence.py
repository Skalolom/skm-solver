"""Regression checks at the historical source and evidence validation boundary."""
import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path

from historical_evidence import source_snapshot, verify_files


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
            path.write_bytes(b'original')
            pins[name] = hashlib.sha256(b'original').hexdigest()
        self.git('add', '.')
        original = self.git('write-tree')
        main = self.root / 'src/main.rs'
        main.write_bytes(b'changed')
        self.git('add', 'src/main.rs')
        changed = self.git('write-tree')
        self.assertEqual(source_snapshot(self.root, original, pins)['src/main.rs'], b'original')
        main.write_bytes(b'original')
        with self.assertRaisesRegex(AssertionError, f'{changed}:src/main.rs: SHA-256 mismatch'):
            source_snapshot(self.root, changed, pins)

    def test_missing_revision_identifies_the_required_snapshot(self):
        self.git('init', '--quiet')
        revision = '0' * 40
        with self.assertRaisesRegex(AssertionError, f'{revision}.*full Git checkout'):
            source_snapshot(self.root, revision, {})

    def test_corrupt_or_missing_evidence_identifies_the_local_file(self):
        path = self.root / 'capture.xz'
        pins = {path.name: hashlib.sha256(b'original').hexdigest()}
        path.write_bytes(b'corrupt')
        with self.assertRaisesRegex(AssertionError, 'capture.xz: SHA-256 mismatch'):
            verify_files(self.root, pins)
        path.unlink()
        with self.assertRaisesRegex(AssertionError, 'missing required evidence.*capture.xz'):
            verify_files(self.root, pins)
