"""Verify archived source bytes separately from the evidence in this checkout."""
import hashlib
import io
import json
import subprocess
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
    """Read every source named by a pinned inventory, without checkout filters."""
    if not expected:
        raise AssertionError(f'Empty historical source inventory for {revision}')
    requests = ''.join(f'{revision}:{name}\n' for name in expected)
    result = subprocess.run(
        ['git', '--no-replace-objects', 'cat-file', '--batch'],
        input=requests.encode(), cwd=root, capture_output=True,
    )
    if result.returncode:
        raise AssertionError(
            f'Cannot read historical sources at {revision}. Use a full Git checkout '
            f'with this commit available. {result.stderr.decode(errors="replace").strip()}'
        )
    # Each successful reply is "<oid> blob <size>\n", raw bytes, then LF.
    # A missing object is a per-request reply even when Git exits successfully.
    stream = io.BytesIO(result.stdout)
    files = {}
    for name, digest in expected.items():
        identity = f'{revision}:{name}'
        header = stream.readline().split()
        if len(header) != 3 or header[1] != b'blob' or not header[2].isdigit():
            raise AssertionError(f'Missing source {identity}. Use a full Git checkout with this commit.')
        files[name] = stream.read(int(header[2]))
        if stream.read(1) != b'\n':
            raise AssertionError(f'Truncated Git response for {identity}')
        verify_digest(identity, files[name], digest)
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
