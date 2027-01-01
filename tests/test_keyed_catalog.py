import json
import tempfile
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path

from localeproof.core import locale_report, parse_json
from scripts.normalize_catalog import main, normalize_catalog

ROOT = Path(__file__).resolve().parents[1] / "examples" / "keyed-catalog"


class KeyedCatalog(unittest.TestCase):
    def test_reordered_records(self):
        en, tg, broken = [
            parse_json((ROOT / name).read_text(encoding="utf-8"))
            for name in ("en.json", "tg.json", "tg-broken.json")
        ]
        self.assertFalse(locale_report(en, tg)["pass"])
        self.assertTrue(locale_report(normalize_catalog(en), normalize_catalog(tg))["pass"])
        report = locale_report(normalize_catalog(en), normalize_catalog(broken))
        self.assertFalse(report["pass"])
        self.assertEqual([(i["path"], i["type"]) for i in report["issues"]],
                         [("/welcome", "placeholder_mismatch")])

    def test_nested_values_custom_fields(self):
        records = [{"key": "plural", "value": {"one": "{n} item", "other": "{n} items"}},
                   {"key": "null", "value": None}]
        self.assertEqual(normalize_catalog(records, "key", "value"),
                         {"plural": {"one": "{n} item", "other": "{n} items"}, "null": None})

    def test_missing_and_extra_ids(self):
        a = normalize_catalog([{"id": "a", "translation": "A"}])
        b = normalize_catalog([{"id": "b", "translation": "B"}])
        report = locale_report(a, b)
        self.assertEqual({(i["path"], i["type"]) for i in report["issues"]},
                         {("/a", "missing"), ("/b", "extra")})

    def test_invalid_records(self):
        for data in ({}, [42], [{"id": "", "translation": "x"}],
                     [{"id": " ", "translation": "x"}], [{"id": 1, "translation": "x"}],
                     [{"translation": "x"}], [{"id": "x"}],
                     [{"id": "x", "translation": ""}, {"id": "x", "translation": ""}]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                normalize_catalog(data)

    def test_cli_safe_output(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.json"
            target = Path(folder) / "normalized.json"
            original = '[{"id":"x","translation":"Ғ"}]'
            source.write_text(original, encoding="utf-8")
            self.assertEqual(main([str(source), str(target)]), 0)
            self.assertEqual(json.loads(target.read_text(encoding="utf-8")), {"x": "Ғ"})
            with redirect_stderr(StringIO()):
                self.assertEqual(main([str(source), str(source)]), 2)
                self.assertEqual(main([str(source), str(target)]), 2)
            self.assertEqual(source.read_text(encoding="utf-8"), original)

    def test_cli_duplicate_json_property(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.json"
            target = Path(folder) / "normalized.json"
            source.write_text('[{"id":"x","id":"y","translation":"x"}]', encoding="utf-8")
            with redirect_stderr(StringIO()):
                self.assertEqual(main([str(source), str(target)]), 2)
            self.assertFalse(target.exists())
