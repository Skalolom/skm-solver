"""Shared admission accounting only; no numerical or acceptance logic."""
import fcntl
import json
import os
import time


def invocation(kind):
    path = os.environ.get('QUALIFIED_EVAL_JOURNAL')
    if not path:
        return
    with open(path, 'a+') as stream:
        fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
        stream.seek(0)
        records = stream.readlines()
        if len(records) >= 512:
            raise RuntimeError('combined 512-invocation allowance exhausted')
        record = dict(ordinal=len(records)+1, kind=kind, time=time.time(),
                      logical_step_reservation=2_000_000)
        stream.seek(0, 2)
        stream.write(json.dumps(record, sort_keys=True)+'\n')
        stream.flush()
