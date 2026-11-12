#!/usr/bin/env python3
"""Preserve a raw study as ordered chunks of one single-threaded XZ stream."""
import hashlib
import json
import lzma
import pathlib
import sys


def package(source, destination):
    destination.mkdir()  # Refuse to overwrite an existing evidence bundle.
    chunks=[]; pending=bytearray(); decoded=hashlib.sha256(); size=0
    compressor=lzma.LZMACompressor(preset=6)
    def drain(final=False):
        while len(pending) >= 8*1024*1024 or final and pending:
            data=bytes(pending[:8*1024*1024]); del pending[:len(data)]
            name=f'raw.txt.xz.{len(chunks):03d}'
            (destination/name).write_bytes(data)
            chunks.append(dict(name=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
    with source.open('rb') as stream:
        while data:=stream.read(1024*1024):
            decoded.update(data); size+=len(data)
            pending.extend(compressor.compress(data)); drain()
    pending.extend(compressor.flush()); drain(final=True)
    manifest=dict(compression='ordered chunks of one xz stream',chunks=chunks,
        decoded_bytes=size,decoded_sha256=decoded.hexdigest(),
        packaging_source_sha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest())
    (destination/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')


if __name__ == '__main__':
    package(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2]))
