"""Materialize the immutable ticket-24 policy with a recorder-only overlay."""
import contextlib
import hashlib
import io
import pathlib
import subprocess
import tarfile
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMMIT = '875de41b3dc46de0e6408ce33bdc7305b132fff5'
VERSION = 'wider-acceptance-v1'
FIXTURE = 'docs/benchmarks/wider-acceptance-fixtures-v1.json'
ADDITIONS = ('scripts/frozen_wider_policy.py', 'scripts/run_wider_acceptance.py',
             'scripts/evaluate_wider_acceptance.py', 'scripts/test_wider_acceptance.py',
             'src/wider_acceptance_challenge.rs', FIXTURE)


def sha(data):
    return hashlib.sha256(data).hexdigest()


@contextlib.contextmanager
def snapshot():
    """Never mix later lifecycle arithmetic into this historical experiment."""
    archive = subprocess.run(['git', 'archive', COMMIT], cwd=ROOT,
                             check=True, capture_output=True).stdout
    with tempfile.TemporaryDirectory(prefix='skm-ticket28-') as directory:
        root = pathlib.Path(directory)
        with tarfile.open(fileobj=io.BytesIO(archive)) as source:
            source.extractall(root, filter='data')
        for relative in ADDITIONS:
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((ROOT / relative).read_bytes())
        main = root / 'src/main.rs'
        main.write_text(main.read_text().replace('mod acceptance_challenge;',
                       'mod acceptance_challenge;\nmod wider_acceptance_challenge;')
                       .replace('acceptance_challenge::run()', 'wider_acceptance_challenge::run()'))
        runner = root / 'scripts/run_foundation_benchmark.py'
        runner.write_text(runner.read_text().replace('independent-acceptance-v1', VERSION))
        yield root
