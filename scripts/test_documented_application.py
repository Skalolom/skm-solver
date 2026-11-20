"""Ticket 75 regressions at the user-confirmed evidence CLI seams."""
import json
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('documented_application.py')


class DocumentedApplicationTests(unittest.TestCase):
    def test_import_refuses_unsupported_structure(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'unsupported.mps'
            output = Path(folder) / 'model.json'
            source.write_text("NAME          BAD\nROWS\n N  COST\nCOLUMNS\n"
                              "    MARK      'MARKER'                 'INTORG'\nENDATA\n")
            result = subprocess.run([sys.executable, str(SCRIPT), 'import',
                                     str(source), str(output)], capture_output=True,
                                    text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('unsupported', result.stderr.lower())
            self.assertFalse(output.exists())

    def test_import_preserves_fixed_and_upper_bounds(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / 'bounds.mps'
            output = Path(folder) / 'model.json'
            source.write_text('NAME          BOUNDS\nROWS\n N  COST\n E  BAL\nCOLUMNS\n'
                              '    X         COST      2             BAL       1\n'
                              '    Y         COST      3             BAL       1\n'
                              'RHS\n    RHS1      BAL       5\nBOUNDS\n'
                              ' UP BND       X         4\n FX BND       Y         2\nENDATA\n')
            result = subprocess.run([sys.executable, str(SCRIPT), 'import',
                                     str(source), str(output)], capture_output=True,
                                    text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            model = json.loads(output.read_text())['model']
            self.assertEqual(model['bounds'], [[float(0).hex(), float(4).hex()],
                                               [float(2).hex(), float(2).hex()]])
            self.assertEqual(model['rows'][0]['lower'], float(5).hex())

    def test_import_retains_standmps_source_alias(self):
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / 'alias.mps', Path(folder) / 'model.json'
            source.write_text('NAME          STANDMPS (STANDATA)\nROWS\n N  COST\n'
                              'COLUMNS\n    X         COST      1\nRHS\nENDATA\n')
            result = subprocess.run([sys.executable, str(SCRIPT), 'import', str(source), str(output)],
                                    capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            record = json.loads(output.read_text())
            self.assertEqual(record['model_name'], 'STANDMPS')
            self.assertEqual(record['name_annotation'], '(STANDATA)')

    def test_check_rejects_transformed_bound_dual_in_original_coordinates(self):
        # min -x, original row x<=80 and original variable x>=0.
        # Moving the row into an upper bound produces rc=-1, pi=0, which
        # is invalid in the ORIGINAL model. pi=-1, rc=0 is exactly valid.
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            h = lambda x: float(x).hex()
            (root / 'worked.mps').write_text('fixture identity')
            (root / 'reference-identity.json').write_text('{}')
            (root / 'worked-scip-settings.json').write_text('{}')
            model = dict(revision='fixture', sense='min', offset=h(0), c=[h(-1)],
                         rows=[dict(a=[[0, h(1)]], lower=None, upper=h(80))],
                         bounds=[[h(0), None]])
            (root / 'worked-model.json').write_text(json.dumps(dict(model=model)))
            digest = lambda name: hashlib.sha256((root / name).read_bytes()).hexdigest()
            packet = dict(model_file_sha256=digest('worked-model.json'),
                          decoded_source_sha256=digest('worked.mps'),
                          executable_identity_sha256=digest('reference-identity.json'),
                          settings_sha256=digest('worked-scip-settings.json'),
                          value_valid=True, dual_valid=True, status='optimal',
                          x=[h(80)], row_dual=[h(0)], reduced_cost=[h(-1)],
                          reported_objective=h(-80))
            for label, pi, rc, usable in [('wrong', 0, -1, False), ('mapped', -1, 0, True)]:
                packet.update(row_dual=[h(pi)], reduced_cost=[h(rc)])
                (root / 'worked-scip-candidate.json').write_text(json.dumps(packet))
                result = subprocess.run([sys.executable, str(SCRIPT.with_name('check_documented_application.py')),
                                         str(root), 'worked', 'scip', str(root / (label+'.json'))],
                                        capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)
                checked = json.loads((root / (label+'.json')).read_text())
                self.assertEqual(checked['usable_approximate_optimal_candidate'], usable)
                self.assertEqual(checked['exactly_valid_optimal_witness'], usable)


if __name__ == '__main__':
    unittest.main()
