# Compare translation records by stable ID

Some localization exports are arrays of records, for example
`[{"id":"welcome","translation":"Hello, {name}!"}]`. Their order may
change across languages. Ordinary JSON arrays are intentionally compared
by index; do not use that mode for unordered translation records.

## Try the recipe

Clone the repository (the adapter is a source-repository helper) and install
LocaleProof locally with Python 3.10 or newer:

```sh
python -m pip install -e .
python scripts/normalize_catalog.py examples/keyed-catalog/en.json en-by-id.json
python scripts/normalize_catalog.py examples/keyed-catalog/tg.json tg-by-id.json
localeproof locale en-by-id.json tg-by-id.json --json --strict
```

The synthetic catalogs have the same two IDs in different order. The check
passes with exit code 0. Normalizing `tg-broken.json` into a different output
file and comparing it against `en-by-id.json` instead reports one placeholder
mismatch at `/welcome` and exits 1.

The helper only extracts each ID and its corresponding value, including
nested plural objects. Metadata such as descriptions is not compared.
For different field names, use `--id-field key --value-field value` on
both inputs. Duplicate IDs, empty/non-string IDs, missing value fields,
duplicate JSON properties and malformed JSON are rejected. Original files
are not modified and existing output files are never overwritten.
The generated dictionaries can also be opened in the browser demo.

This recipe is for top-level arrays of ID-keyed records; it is not an
automatic schema detector or a full Weblate adapter. A true ordered list
should remain a list. Review missing and extra keys against the intended
translation scope rather than assuming they are all defects.

## Real-world format

The approach was motivated by the public [DELTA Resilience Tajik Weblate
catalog](https://weblate.undrr.org/projects/delta-resilience/delta-app/tg/).
Its [English](https://github.com/PreventionWeb/delta/blob/weblate/locales/app/en.json)
and [Tajik](https://github.com/PreventionWeb/delta/blob/weblate/locales/app/tg.json)
exports use stable IDs. LocaleProof is independent of that project.
The fixtures above are synthetic; no external catalogs are bundled.
