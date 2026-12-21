"""Verify archived source bytes separately from the evidence in this checkout."""
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path


# The ticket-41 capture predates its commit. Its recorded HEAD lacks the
# ordering code, but the published tree matches every recorded source digest.
ORDERING_REVISION = '0a84e8156aedbd00d2004c105dea07fd1d2a15ef'


def verify_digest(name: str, data: bytes, expected: str) -> None:
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise AssertionError(f'{name}: SHA-256 mismatch (expected {expected}, got {actual})')


def read_evidence(path: Path) -> bytes:
    try:
        return path.read_bytes()
    except FileNotFoundError as error:
        raise AssertionError(f'missing required evidence: {path}') from error


def verified_inventory(path: Path, expected: str) -> dict:
    data = read_evidence(path)
    verify_digest(str(path), data, expected)
    return json.loads(data)


def source_snapshot(root: Path, revision: str, expected: dict[str, str]) -> dict[str, bytes]:
    """Verify one Git source tree without checking it out or executing it."""
    result = subprocess.run(
        ['git', '--no-replace-objects', 'archive', '--format=tar', revision,
         'Cargo.toml', 'Cargo.lock', 'scripts', 'src'],
        cwd=root, capture_output=True,
    )
    if result.returncode:
        raise AssertionError(
            f'Cannot read historical sources at {revision}. Use a full Git checkout '
            f'with this commit available. {result.stderr.decode(errors="replace").strip()}'
        )
    files = {}
    with tarfile.open(fileobj=io.BytesIO(result.stdout), mode='r:') as archive:
        for entry in archive:
            if entry.isdir():
                continue
            source = archive.extractfile(entry) if entry.isfile() else None
            if source is None:
                raise AssertionError(f'Expected a source file at {revision}:{entry.name}')
            files[entry.name] = source.read()
    if files.keys() != expected.keys():
        raise AssertionError(
            f'Historical source inventory differs at {revision}: '
            f'missing {sorted(expected.keys() - files.keys())}, '
            f'unexpected {sorted(files.keys() - expected.keys())}'
        )
    for name, digest in expected.items():
        verify_digest(f'{revision}:{name}', files[name], digest)
    return files


def verify_files(root: Path, expected: dict[str, str], *,
                 sources: dict[str, bytes] | None = None) -> None:
    """Predecessor inventories can repeat source pins alongside local artifacts."""
    for name, digest in expected.items():
        if sources is not None and name in sources:
            data = sources[name]
        else:
            data = read_evidence(root / name)
        verify_digest(name, data, digest)
