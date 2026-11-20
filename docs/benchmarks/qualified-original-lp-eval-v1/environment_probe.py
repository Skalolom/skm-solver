"""Read installed identities only; no installation, download or solver call."""
import hashlib
import importlib
import json
import pathlib
import platform
import shutil
import subprocess
import sys

modules = [importlib.import_module(name) for name in ('math', '_struct', '_json', '_hashlib',
           '_lzma', 'zlib', '_posixsubprocess', 'resource')]
files = [pathlib.Path(sys.executable).resolve()]+[pathlib.Path(m.__file__).resolve() for m in modules]
metadata = dict(python=sys.version, platform=platform.platform(), executable=sys.executable,
                native_sha256={str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files})
captures = {}
for name, command in [('rustc', ['rustc', '-Vv']), ('cargo', ['cargo', '-V']),
                      ('macos', ['sw_vers']), ('hardware', ['sysctl', '-n', 'hw.model'])]:
    result = subprocess.run(command, capture_output=True, text=True, timeout=10)
    captures[name] = dict(command=command, returncode=result.returncode,
                          stdout=result.stdout, stderr=result.stderr)
linkage = {}
if shutil.which('otool'):
    for path in files:
        result = subprocess.run(['otool', '-L', str(path)], capture_output=True, text=True, timeout=10)
        linkage[str(path)] = dict(returncode=result.returncode, stdout=result.stdout, stderr=result.stderr)
metadata.update(captures=captures, native_linkage=linkage,
                shared_cache_library_bytes='Unavailable; OS/kernel identity pinned, native extensions/executable hashed',
                build='cargo build --locked --offline --release; unchanged Rust sources; no numerical probe')
print(json.dumps(metadata, sort_keys=True, indent=2))
