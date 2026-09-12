'''Tests for the argparse entry point.'''

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from abiextract import main

TOKEN_ABI = [
    {'type': 'function', 'name': 'transfer', 'inputs': [
        {'type': 'address'}, {'type': 'uint256'}]},
    {'type': 'event', 'name': 'Transfer', 'inputs': [
        {'type': 'address'}, {'type': 'address'}, {'type': 'uint256'}]},
]


class CliTest(unittest.TestCase):
    def _write(self, folder, payload):
        path = Path(folder) / 'token.abi.json'
        path.write_text(json.dumps(payload), encoding='utf-8')
        return path

    def test_selectors_only(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self._write(folder, TOKEN_ABI)
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main([str(path), '--selectors'])
        self.assertEqual(code, 0)
        self.assertIn('a9059cbb  transfer(address,uint256)', buffer.getvalue())
        self.assertNotIn('Transfer', buffer.getvalue())

    def test_json_mode(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self._write(folder, TOKEN_ABI)
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                main([str(path), '--events', '--json'])
        rows = json.loads(buffer.getvalue())
        self.assertEqual(rows[0]['kind'], 'event')
        self.assertEqual(len(rows[0]['topic']), 64)

    def test_broken_json_exits_one(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'broken.json'
            path.write_text('{', encoding='utf-8')
            errors = io.StringIO()
            with redirect_stderr(errors):
                code = main([str(path)])
        self.assertEqual(code, 1)
        self.assertIn('abiextract:', errors.getvalue())


if __name__ == '__main__':
    unittest.main()
