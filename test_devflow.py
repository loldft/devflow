import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from devflow import scan, main


class DevFlowTests(unittest.TestCase):
    def test_metrics_and_findings(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'sample.py').write_text('class A:\n    pass\ndef foo():\n    # TODO: add tests\n    pass\n', encoding='utf-8')
            (root / 'bad.py').write_text('def broken(', encoding='utf-8')
            report = scan(root)
            self.assertEqual(report['files'], 2)
            self.assertEqual(report['classes'], 1)
            self.assertEqual(report['functions'], 1)
            self.assertEqual(report['todos'], 1)
            self.assertEqual({i['kind'] for i in report['issues']}, {'syntax-error', 'missing-docstring'})

    def test_ignore_directories_and_strings(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / '.venv').mkdir()
            (root / '.venv' / 'ignore.py').write_text('bad syntax here', encoding='utf-8')
            (root / 'ok.py').write_text('message = "TODO"\ndef okay():\n    """Documented."""\n    return 1\n', encoding='utf-8')
            report = scan(root)
            self.assertEqual(report['files'], 1)
            self.assertEqual(report['todos'], 0)
            self.assertEqual(report['issues'], [])

    def test_json_and_strict(self):
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / 'bad.py').write_text('def broken(', encoding='utf-8')
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = main([temp, '--json', '--strict'])
            self.assertEqual(code, 1)
            self.assertEqual(json.loads(output.getvalue())['files'], 1)

    def test_invalid_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                scan(Path(temp) / 'missing')


if __name__ == '__main__':
    unittest.main()
