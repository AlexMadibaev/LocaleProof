import io
import unittest
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from localeproof.core import required_chars, font_report, locale_report, parse_json, placeholders, rank_fonts

def build_font(chars, flavor=None):
    fb=FontBuilder(1000,isTTF=True); glyph_order=[".notdef"]+["g"+str(ord(c)) for c in chars]
    fb.setupGlyphOrder(glyph_order);fb.setupCharacterMap({ord(c):"g"+str(ord(c)) for c in chars})
    glyphs={}
    for g in glyph_order:
        pen=TTGlyphPen(None);pen.moveTo((0,0));pen.lineTo((200,0));pen.lineTo((200,200));pen.closePath();glyphs[g]=pen.glyph()
    fb.setupGlyf(glyphs);fb.setupHorizontalMetrics({g:(500,0) for g in glyph_order});fb.setupHorizontalHeader(ascent=800,descent=-200)
    fb.setupNameTable({"familyName":"Synthetic Test","styleName":"Regular","uniqueFontIdentifier":"SyntheticTest","fullName":"Synthetic Test","psName":"SyntheticTest"})
    fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200);fb.setupPost();fb.setupMaxp()
    fb.font.flavor=flavor;bio=io.BytesIO();fb.save(bio);return bio.getvalue()

class Core(unittest.TestCase):
    def test_tajik(self):
        chars=required_chars(["tg"])
        self.assertTrue(set("ҒғӢӣҚқӮӯҲҳҶҷ")<=chars)
        self.assertEqual(len(chars),70)
    def test_uzbek_2027_opt_in(self):
        legacy = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzʻʼ")
        new = required_chars(["uz-2027"])
        self.assertEqual(required_chars(["uz"]), legacy)
        self.assertEqual(len(new), 57)
        self.assertEqual(new - legacy, set("ĞğÖöŞşÇç"))
        self.assertEqual(legacy - new, set("CcWwʻ"))
        old_font = build_font(sorted(legacy))
        self.assertTrue(font_report(old_font, locales=["uz"])["pass"])
        missing = font_report(old_font, locales=["uz-2027"])
        self.assertEqual((missing["present"], missing["required"], missing["pass"]), (49,57,False))
        self.assertEqual({x["char"] for x in missing["missing"]}, set("ĞğÖöŞşÇç"))
        self.assertTrue(font_report(build_font(sorted(new)), locales=["uz-2027"])["pass"])
        self.assertEqual(required_chars([], "O\u0308 G\u0306 S\u0327 C\u0327"), set("ÖĞŞÇ"))
        self.assertEqual(required_chars(["uz-2027"], "CcWwʻ"), legacy | new)
    def test_kazakh(self): self.assertEqual(len(required_chars(["kk"])),84)
    def test_normalization(self): self.assertEqual(required_chars([],"и\u0304 \n"),{"ӣ"})
    def test_missing(self):
        r=font_report(build_font("ABC"),locales=[],sample="ABӢ",filename="test.ttf")
        self.assertEqual(r["present"],2);self.assertEqual(r["missing"][0]["codepoint"],"U+04E2");self.assertFalse(r["pass"])
    def test_full(self): self.assertTrue(font_report(build_font("Aa"),locales=[],sample="Aa")["pass"])
    def test_woff(self): self.assertTrue(font_report(build_font("Aa","woff"),locales=[],sample="Aa")["pass"])
    def test_woff2(self):
        try: data=build_font("Aa","woff2")
        except ImportError: self.skipTest("Brotli not installed")
        self.assertTrue(font_report(data,locales=[],sample="Aa")["pass"])
    def test_invalid_font(self):
        with self.assertRaises(ValueError): font_report(b"bad",locales=["en"])
    def test_diff(self):
        a={"n":{"aa":"Hey {who}","bb":"Text","cc":"Hello world"},"arr":[1,2],"weird/key":"x"}
        b={"n":{"aa":"Привет","cc":"Hello world","other":3},"arr":[True],"extra":True}
        r=locale_report(a,b);self.assertEqual(r["errors"],5);self.assertEqual(r["warnings"],3)
        self.assertIn("/weird~1key",[i["path"] for i in r["issues"]])
    def test_equal_warning(self):
        r=locale_report({"a":"Same exact string"},{"a":"Same exact string"});self.assertTrue(r["pass"]);self.assertEqual(r["warnings"],1)
    def test_empty(self): self.assertFalse(locale_report({"a":"hello"},{"a":" "})["pass"])
    def test_placeholders(self):
        self.assertEqual(placeholders("Hi {{name}} {name} ${name} %2$s %%"),{"{{name}}":1,"{name}":1,"${name}":1,"%2$s":1})
        self.assertTrue(locale_report({"x":"Hello {name}"},{"x":"Привет {name}"})["pass"])
    def test_placeholder_delimiters(self):
        cases = [
            ("Hello, {name}!", "Салом, {name}!", True),
            ("Hello, {name}!", "Салом, {{name}}!", False),
            ("Hello, {name}!", "Салом, ${name}!", False),
            ("Hello, {{name}}!", "Салом, {name}!", False),
            ("Hello, ${name}!", "Салом, {{name}}!", False),
            ("Hello, {{ name }}!", "Салом, {{name}}!", True),
            ("Hello, ${ name }!", "Салом, ${name}!", True),
            ("Hello, {name} {name}!", "Салом, {name}!", False),
            ("Hello, {first} {last}!", "Салом, {last} {first}!", True),
            ("Hello, %2$s!", "Салом, %2$d!", False),
        ]
        for source, translated, expected in cases:
            with self.subTest(source=source, translated=translated):
                result = locale_report({"welcome":source},{"welcome":translated})
                self.assertEqual(expected,result["pass"])
        result = locale_report({"welcome":"Hello, {name}!"},{"welcome":"Салом, {{name}}!"})
        self.assertEqual(result["issues"][0]["missing"],{"{name}":1})
        self.assertEqual(result["issues"][0]["extra"],{"{{name}}":1})
    def test_font_rank(self):
        r=rank_fonts([("Latin",build_font("Aa")),("Complete",build_font("AaӢ")),("Invalid",b"bad")],locales=[],sample="AaӢ")
        self.assertEqual([v["filename"] for v in r["fonts"]],["Complete","Latin","Invalid"])
        self.assertEqual(r["full_matches"],1);self.assertTrue(r["pass"])
    def test_upstream_tajik_fonts(self):
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]/"browser"/"fonts"
        rows=rank_fonts([(p.name,p.read_bytes()) for p in (root/"unbounded.ttf",root/"fira-sans-regular.ttf")],locales=["tg"],sample="Ғғ Ӣӣ Ққ Ӯӯ Ҳҳ Ҷҷ")["fonts"]
        self.assertEqual(rows[0]["filename"],"fira-sans-regular.ttf")
        self.assertEqual(rows[0]["coverage"],100.0)
        self.assertEqual(rows[1]["coverage"],82.86)
        self.assertEqual({m["char"] for m in rows[1]["missing"]},set("ҒғӢӣҚқӮӯҲҳҶҷ"))
    def test_duplicate_keys(self):
        with self.assertRaises(ValueError): parse_json('{"x":1,"x":2}')
