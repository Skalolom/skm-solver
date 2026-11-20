"""Synthetic tests at the previously confirmed formulation-mapping CLI seam."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class StandgubMappingTests(unittest.TestCase):
    def test_complete_marker_mapping_preserves_coefficients_and_bounds(self):
        # Explicit group: x+y=2, ordinary row: x-y=0, 0<=x<=3, y>=0.
        marker = """NAME          STANDGUB (STANDATA)
ROWS
 E  'EGROUP'
 E  'ENDX'
 N  COST
 E  BALANCE
COLUMNS
    GROUP     'EGROUP'            2.
    x         COST                1.   BALANCE             1.
    y         BALANCE            -1.
    END       'ENDX'              0.
RHS
BOUNDS
 UP BOUND     x                   3.
ENDATA
"""
        stripped = marker.replace(" E  'EGROUP'\n", '').replace(" E  'ENDX'\n", '').replace(
            "    GROUP     'EGROUP'            2.\n", '').replace("    END       'ENDX'              0.\n", '')
        explicit = stripped.replace(' E  BALANCE\n', ' E  BALANCE\n E  GROUP\n').replace(
            '    y         BALANCE            -1.\n', '    y         BALANCE            -1.\n    x         GROUP               1.\n    y         GROUP               1.\n').replace('RHS\n', 'RHS\n    RHS       GROUP               2.\n')
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            paths = [root/name for name in ('c.mps', 'f.mps', 'screen.mps', 'explicit.mps')]
            for path, value in zip(paths, (marker, ''.join(' '+line+'\n' for line in marker.splitlines()), stripped, explicit)):
                path.write_text(value)
            output = root/'audit.json'
            result = subprocess.run([sys.executable, str(Path(__file__).with_name('audit_standgub_mapping.py')),
                                     *map(str, paths), str(output)], capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(output.read_text())
            self.assertTrue(report['decoder_fields_equal'])
            self.assertTrue(report['marker_stripped_equals_standata'])
            self.assertTrue(report['explicit_identity_established'])
            self.assertEqual(report['groups'], [{'marker_column': 'GROUP', 'members': ['x', 'y'],
                                                'rhs': '2', 'explicit_row': 'GROUP'}])

            # An identity failure is a diagnostic, not a proof that no other
            # equivalence exists. Keep the changed source, do not repair it.
            paths[3].write_text(explicit.replace('BALANCE            -1.', 'BALANCE             1.'))
            changed = root/'changed.json'
            command = [sys.executable, str(Path(__file__).with_name('audit_standgub_mapping.py')),
                       *map(str, paths), str(changed)]
            result = subprocess.run(command, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(json.loads(changed.read_text())['explicit_identity_established'])
            self.assertEqual(json.loads(changed.read_text())['common_coefficient_differences'],
                             [{'row': 'BALANCE', 'column': 'y', 'marker': '-1', 'explicit': '1'}])

            # The source-to-explicit mapping must reject a missing member.
            paths[3].write_text(explicit.replace('    y         GROUP               1.\n', ''))
            command[-1] = str(root/'invalid.json')
            result = subprocess.run(command, capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('group member/coefficient mismatch', result.stderr)
            self.assertFalse((root/'invalid.json').exists())

            # Unsupported extensions must fail, never silently drop a row.
            paths[3].write_text(explicit.replace('BOUNDS\n', 'RANGES\n'))
            result = subprocess.run(command, capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('unsupported section order', result.stderr)


if __name__ == '__main__':
    unittest.main()
