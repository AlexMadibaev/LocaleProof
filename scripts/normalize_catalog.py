"""Convert a JSON array of translation records to a key-indexed catalog."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from localeproof.core import parse_json


def normalize_catalog(records: Any, id_field: str = "id", value_field: str = "translation") -> dict:
    if not isinstance(records, list):
        raise ValueError("Expected a top-level JSON array")
    result: dict[str, Any] = {}
    for n, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"Record {n}: expected an object")
        key = record.get(id_field)
        if not isinstance(key, str) or not key.strip():
            raise ValueError(f"Record {n}: expected a non-empty string ID in {id_field!r}")
        if key in result:
            raise ValueError(f"Record {n}: duplicate record ID {key!r}")
        if value_field not in record:
            raise ValueError(f"Record {n}: missing {value_field!r}")
        result[key] = record[value_field]
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path, help="New file; existing files are never overwritten")
    parser.add_argument("--id-field", default="id")
    parser.add_argument("--value-field", default="translation")
    args = parser.parse_args(argv)
    try:
        result = normalize_catalog(parse_json(args.source.read_text(encoding="utf-8-sig")),
                                   args.id_field, args.value_field)
        output = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        with args.output.open("x", encoding="utf-8") as target:
            target.write(output)
    except (OSError, ValueError) as exc:
        print(f"normalize_catalog: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
