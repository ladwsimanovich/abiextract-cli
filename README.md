# abiextract-cli

Extract 4-byte function selectors and 32-byte event topics from an ABI JSON file.

## Quick start

```
python src/abiextract.py token.abi.json --selectors
```

```
0x095ea7b3  approve(address,uint256)
0x70a08231  balanceOf(address)
0xa9059cbb  transfer(address,uint256)
```

Event topics use the full 32-byte hash:

```
python src/abiextract.py token.abi.json --events
```

```
0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef  Transfer(address,address,uint256)
```

## Options

| flag | meaning |
| --- | --- |
| `--selectors` | print function selectors only |
| `--events` | print event topics only |
| `--errors` | include custom error selectors |
| `--json` | emit a JSON array instead of text |

Flags combine, so `--selectors --events` prints both groups. With no flag the tool prints functions and events. Rows come back sorted by signature, which keeps diffs between two ABI revisions readable.

## How it works

The signature is rebuilt from the canonical types in the ABI: tuples become `(uint256,bool)`, and arrays keep their suffix such as `(address,uint256)[]`. That signature is hashed with Keccak-256, the pre-NIST padding Ethereum uses. SHA3-256 is not a drop-in replacement here, because the padding byte differs and the digests diverge for the same input. Selectors are the first four bytes of the digest; event topics are all thirty-two.

## Exit codes

- `0` extraction finished
- `1` missing file, unreadable JSON, or an entry with no name

## Layout

```
src/keccak.py      Keccak-256 implementation
src/abi_core.py    signature, selector and topic helpers
src/abiextract.py  argparse CLI
tests/             unittest suites
```

## Tests

```
python -m unittest discover -s tests -v
```

## Limits

Anonymous events are hashed the same way as named ones. Proxy resolution and bytecode scanning are out of scope: the tool only reads ABI JSON. A `tuple` component list that is missing produces an empty pair of parentheses rather than an error.
