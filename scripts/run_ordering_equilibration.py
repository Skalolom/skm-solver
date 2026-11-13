#!/usr/bin/env python3
"""Replay ticket 40's full supplied-bit corpus with bounded complementary proofs."""
import os
import pathlib
import sys
from run_dependency_controlled import protocol, retained
from run_foundation_benchmark import main

if __name__ == '__main__':
    assert len(sys.argv) == 2, 'usage: run_ordering_equilibration.py OUTPUT'
    output = pathlib.Path(sys.argv[1]).resolve()
    replay = output.with_suffix('.input')
    replay.write_text(''.join(protocol(retained())))
    os.environ['DEPENDENCY_REPLAY'] = str(replay)
    main(output, 'ordering-equilibration')
