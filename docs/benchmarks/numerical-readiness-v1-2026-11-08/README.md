# Complete numerical-readiness-v1 raw evidence

Every warm-up and measured observation is retained. The complete gzip stream is
split into ordered byte fragments below to keep each Git object at most 32 MiB.
These are fragments of one gzip file, not independently decodable gzip members.
No numerical records are removed or deduplicated.

From the repository root:

```sh
cat docs/benchmarks/numerical-readiness-v1-2026-11-08/raw.txt.gz.* > /tmp/numerical-readiness-v1.txt.gz
python3 -B scripts/evaluate_readiness.py /tmp/numerical-readiness-v1.txt.gz
```

The evaluator supports the reconstructed gzip directly. To rerun Python evidence
tests, decompress it to a plain .txt file with Python's gzip module or gunzip.
The [manifest](manifest.json) records ordering, fragment SHA-256 hashes, complete
gzip SHA-256 and compressed/uncompressed byte counts. Expected complete hash:

`48db2ef9430079d00cf043cd539da23c02d837e62648307945af01d1405fd646`

| Fragment | Bytes |
| --- | ---: |
| [raw.txt.gz.000](raw.txt.gz.000) | 33,554,432 |
| [raw.txt.gz.001](raw.txt.gz.001) | 33,554,432 |
| [raw.txt.gz.002](raw.txt.gz.002) | 33,554,432 |
| [raw.txt.gz.003](raw.txt.gz.003) | 33,554,432 |
| [raw.txt.gz.004](raw.txt.gz.004) | 33,554,432 |
| [raw.txt.gz.005](raw.txt.gz.005) | 33,554,432 |
| [raw.txt.gz.006](raw.txt.gz.006) | 33,554,432 |
| [raw.txt.gz.007](raw.txt.gz.007) | 4,763,857 |
