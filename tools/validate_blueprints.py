#!/usr/bin/env python3
"""Validate authentik blueprints against the pinned authentik schema.

Checks every entry's model exists and every attribute is known, and enum values are allowed.
Custom tags (!KeyOf, !Find, !Env, ...) are accepted as placeholders.
Usage: python3 tools/validate_blueprints.py [blueprint_dir] [schema.json]
"""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


class Tag:
    def __init__(self, tag, value):
        self.tag, self.value = tag, value


def _any(loader, suffix, node):
    if isinstance(node, yaml.ScalarNode):
        val = loader.construct_scalar(node)
    elif isinstance(node, yaml.SequenceNode):
        val = loader.construct_sequence(node, deep=True)
    else:
        val = loader.construct_mapping(node, deep=True)
    return Tag(suffix, val)


class Loader(yaml.SafeLoader):
    pass


Loader.add_multi_constructor("!", _any)


def main():
    bdir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "identity" / "blueprints"
    schema_path = Path(sys.argv[2]) if len(sys.argv) > 2 else next((ROOT / "identity").glob("schema-*.json"))
    schema = json.loads(schema_path.read_text())
    defs = schema.get("$defs") or schema.get("definitions")
    errors = []
    for f in sorted(bdir.glob("*.yaml")):
        doc = yaml.load(f.read_text(encoding="utf-8"), Loader=Loader)
        if doc.get("version") != 1:
            errors.append(f"{f.name}: version must be 1")
        entries = doc.get("entries", [])
        if isinstance(entries, dict):
            entries = [x for group in entries.values() for x in group]
        for i, e in enumerate(entries):
            if not isinstance(e, dict):
                errors.append(f"{f.name}[{i}]: entry is not a mapping")
                continue
            model = e.get("model")
            d = defs.get(f"model_{model}")
            if d is None:
                errors.append(f"{f.name}[{i}]: unknown model {model}")
                continue
            props = d.get("properties", {})
            for k, v in (e.get("attrs") or {}).items():
                if k not in props:
                    errors.append(f"{f.name}[{i}] {model}: unknown attribute '{k}'")
                    continue
                enum = props[k].get("enum")
                if enum and not isinstance(v, Tag) and v not in enum:
                    errors.append(f"{f.name}[{i}] {model}.{k}: '{v}' not in {enum}")
    for e in errors:
        print("ERROR", e)
    print(f"checked {len(list(bdir.glob('*.yaml')))} blueprint(s) against {schema_path.name}: {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
