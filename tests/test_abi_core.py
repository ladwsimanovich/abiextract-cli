'''Tests for signature building, selectors and topics.'''

import json
import sys
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / 'src'
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from abi_core import AbiError, collect, load_abi, selector, signature, topic
from keccak import keccak256


class KeccakTest(unittest.TestCase):
    def test_empty_input(self):
        self.assertEqual(
            keccak256(b'').hex(),
            'c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470',
        )

    def test_single_zero_byte(self):
        self.assertEqual(
            keccak256(b'\x00').hex(),
            'bc36789e7a1e281436464229828f817d6612f7b477d66591ff96a9e064bcc98a',
        )


class SignatureTest(unittest.TestCase):
    def test_transfer_selector(self):
        entry = {'type': 'function', 'name': 'transfer', 'inputs': [
            {'type': 'address'}, {'type': 'uint256'}]}
        self.assertEqual(signature(entry), 'transfer(address,uint256)')
        self.assertEqual(selector(entry), 'a9059cbb')

    def test_transfer_event_topic(self):
        entry = {'type': 'event', 'name': 'Transfer', 'inputs': [
            {'type': 'address'}, {'type': 'address'}, {'type': 'uint256'}]}
        self.assertEqual(
            topic(entry),
            'ddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef',
        )

    def test_tuple_input(self):
        entry = {'type': 'function', 'name': 'fill', 'inputs': [
            {'type': 'tuple', 'components': [
                {'type': 'uint256'}, {'type': 'bool'}]}]}
        self.assertEqual(signature(entry), 'fill((uint256,bool))')

    def test_tuple_array_input(self):
        entry = {'type': 'function', 'name': 'batch', 'inputs': [
            {'type': 'tuple[]', 'components': [{'type': 'address'}]}]}
        self.assertEqual(signature(entry), 'batch((address)[])')

    def test_fixed_size_tuple_array(self):
        entry = {'type': 'function', 'name': 'settle', 'inputs': [
            {'type': 'tuple[2]', 'components': [
                {'type': 'address'}, {'type': 'uint96'}]}]}
        self.assertEqual(signature(entry), 'settle((address,uint96)[2])')

    def test_nested_tuple_component(self):
        entry = {'type': 'function', 'name': 'route', 'inputs': [
            {'type': 'tuple', 'components': [
                {'type': 'tuple', 'components': [{'type': 'address'}]},
                {'type': 'bytes'}]}]}
        self.assertEqual(signature(entry), 'route(((address),bytes))')


class CollectTest(unittest.TestCase):
    def test_skips_constructor(self):
        document = [
            {'type': 'constructor', 'inputs': []},
            {'type': 'function', 'name': 'pause', 'inputs': []},
        ]
        rows = collect(document, ('function',))
        self.assertEqual([row['name'] for row in rows], ['pause'])

    def test_object_wrapper_is_accepted(self):
        payload = {'abi': [{'type': 'error', 'name': 'Denied', 'inputs': []}]}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'wrapped.json'
            path.write_text(json.dumps(payload), encoding='utf-8')
            document = load_abi(path)
        self.assertEqual(collect(document, ('error',))[0]['name'], 'Denied')

    def test_rejects_scalar_document(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'bad.json'
            path.write_text('42', encoding='utf-8')
            with self.assertRaises(AbiError):
                load_abi(path)
