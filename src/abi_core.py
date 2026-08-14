'''Turn ABI JSON entries into canonical signatures, selectors and topics.'''

import json
from pathlib import Path

from keccak import keccak256


class AbiError(ValueError):
    '''Raised when the ABI document cannot be interpreted.'''


def canonical_type(param):
    '''Return the canonical type string for one input or output parameter.'''
    kind = param.get('type')
    if not isinstance(kind, str) or not kind:
        raise AbiError('parameter without a type')
    if not kind.startswith('tuple'):
        return kind
    components = param.get('components') or []
    inner = ','.join(canonical_type(component) for component in components)
    return '(' + inner + ')' + kind[len('tuple'):]


def signature(entry):
    '''Build name(type,type) using the canonical form of every input.'''
    name = entry.get('name')
    if not name:
        raise AbiError('entry without a name')
    inputs = entry.get('inputs') or []
    return name + '(' + ','.join(canonical_type(item) for item in inputs) + ')'


def selector(entry):
    '''First four bytes of the signature hash, as lowercase hex.'''
    return keccak256(signature(entry).encode('utf-8'))[:4].hex()


def topic(entry):
    '''Full 32-byte signature hash, as lowercase hex.'''
    return keccak256(signature(entry).encode('utf-8')).hex()


def load_abi(path):
    '''Read a JSON file and return the list of ABI entries inside it.'''
    raw = Path(path).read_text(encoding='utf-8')
    try:
        document = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise AbiError('invalid JSON in ' + str(path) + ': ' + str(exc)) from exc
    if isinstance(document, dict):
        document = document.get('abi')
    if not isinstance(document, list):
        raise AbiError("ABI document must be a list or an object with an 'abi' key")
    return document


def collect(document, kinds=('function', 'event', 'error')):
    '''Return one row per matching entry, sorted by signature.'''
    rows = []
    for entry in document:
        if not isinstance(entry, dict):
            raise AbiError('ABI entries must be objects')
        kind = entry.get('type', 'function')
        if kind not in kinds:
            continue
        text = signature(entry)
        row = {'kind': kind, 'name': entry.get('name'), 'signature': text}
        if kind == 'event':
            row['topic'] = topic(entry)
        else:
            row['selector'] = selector(entry)
        rows.append(row)
    rows.sort(key=lambda item: item['signature'])
    return rows
