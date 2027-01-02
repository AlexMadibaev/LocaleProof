"""Pure checks and deterministic serializable reports."""
from __future__ import annotations
import io
import json
import re
import unicodedata as ud
from collections import Counter
from pathlib import Path
from typing import Any

LATIN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
RUSSIAN = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
ALPHABETS = {
    "en": LATIN,
    "ru": RUSSIAN,
    "tg": "АБВГҒДЕЁЖЗИӢЙКҚЛМНОПРСТУӮФХҲЧҶШЪЭЮЯ",
    "kk": RUSSIAN + "ӘҒҚҢӨҰҮҺІ",
    "uz": LATIN + "ʻʼ",
    # Opt-in preview of the alphabet in Law O‘RQ-1184 (effective 2027-04-22).
    "uz-2027": "ABDEFGĞHIJKLMNOÖPQRSŞÇTUVXYZʼ",
}
LABELS = {"en":"English","ru":"Russian","tg":"Tajik","kk":"Kazakh (Cyrillic)","uz":"Uzbek (Latin)","uz-2027":"Uzbek (2027 alphabet preview)"}
MAX_FONT_BYTES = 20 * 1024 * 1024

def required_chars(locales: list[str] | tuple[str,...], sample: str = "") -> set[str]:
    result: set[str] = set()
    for locale in locales:
        if locale not in ALPHABETS:
            raise ValueError(f"Unknown locale: {locale}. Choose {', '.join(ALPHABETS)}")
        alphabet = ALPHABETS[locale]
        result.update(alphabet + alphabet.lower())
    # NFC keeps combining marks that cannot be composed. Skip control chars,
    # whitespace and formatting-only codepoints: cmap alone cannot validate shaping.
    result.update(c for c in ud.normalize("NFC", sample) if not c.isspace() and ud.category(c)[0] != "C")
    return result

def font_report(data: bytes, *, filename: str = "font", locales: list[str], sample: str = "") -> dict:
    if not data or len(data) > MAX_FONT_BYTES:
        raise ValueError("Font must contain 1 byte–20 MiB")
    from fontTools.ttLib import TTFont, TTLibError
    required = required_chars(locales, sample)
    if not required:
        raise ValueError("Choose a locale or enter sample text")
    try:
        with TTFont(io.BytesIO(data), lazy=True, recalcBBoxes=False, recalcTimestamp=False) as font:
            cmap = font.getBestCmap() or {}
            present = {c for c in required if cmap.get(ord(c)) not in (None, ".notdef")}
            name = font["name"].getBestFamilyName() if "name" in font else None
    except ImportError as exc:
        raise ValueError("WOFF2 support requires Brotli: install localeproof with fonttools[woff]") from exc
    except (TTLibError, KeyError, OSError, ValueError, IndexError) as exc:
        raise ValueError(f"Cannot read font: {exc}") from exc
    missing = sorted(required - present, key=ord)
    per_locale = []
    for code in locales:
        chars = required_chars([code])
        miss = sorted(chars - present, key=ord)
        per_locale.append({"locale":code,"name":LABELS[code],"required":len(chars),"present":len(chars)-len(miss),"missing":miss})
    return {"kind":"font","filename":Path(filename).name,"family":name or Path(filename).stem,"required":len(required),
            "present":len(present),"coverage":round(len(present)/len(required)*100,2),
            "missing":[{"char":c,"codepoint":f"U+{ord(c):04X}","name":ud.name(c,"UNKNOWN")} for c in missing],
            "locales":per_locale,"pass":not missing,
            "limitations":"Unicode cmap coverage only; not shaping, visual fidelity or actual browser fallback."}

def parse_json(text: str) -> Any:
    def pairs(p):
        out={}
        for k,v in p:
            if k in out: raise ValueError(f"Duplicate JSON property: {k}")
            out[k]=v
        return out
    def constant(raw):
        raise ValueError(f"Non-standard JSON constant: {raw}")
    return json.loads(text,object_pairs_hook=pairs,parse_constant=constant)

def pointer(path: tuple[str,...]) -> str:
    return "/" + "/".join(x.replace("~","~0").replace("/","~1") for x in path) if path else ""

def type_name(x: Any) -> str:
    return "null" if x is None else "boolean" if isinstance(x,bool) else "object" if isinstance(x,dict) else "array" if isinstance(x,list) else "number" if isinstance(x,(float,int)) else "string"

# Capture common placeholder conventions. ICU complex grammar is deliberately out of scope.
TOKENS = re.compile(r"\{\{\s*([\w.-]+)\s*\}\}|\$\{\s*([\w.-]+)\s*\}|(?<![\{$])\{\s*([\w.-]+)\s*\}(?!\})|(?<!%)%(?:\d+\$)?[sdif]")
def placeholders(s: str) -> Counter:
    result = Counter()
    for match in TOKENS.finditer(s):
        double, dollar, single = match.groups()
        if double is not None:
            key = "{{" + double + "}}"
        elif dollar is not None:
            key = "${" + dollar + "}"
        elif single is not None:
            key = "{" + single + "}"
        else:
            key = match.group(0)
        result[key] += 1
    return result

def locale_report(reference: Any, translation: Any) -> dict:
    issues=[]
    compared=0
    def issue(kind, path, **kw):
        issues.append({"type":kind,"path":pointer(path),**kw})
    def walk(a,b,path=()):
        nonlocal compared
        ta,tb=type_name(a),type_name(b)
        if ta!=tb:
            issue("type_mismatch",path,expected=ta,actual=tb)
            return
        if ta=="object":
            for k in sorted(a.keys()-b.keys()): issue("missing",path+(k,))
            for k in sorted(b.keys()-a.keys()): issue("extra",path+(k,))
            for k in sorted(a.keys()&b.keys()): walk(a[k],b[k],path+(k,))
        elif ta=="array":
            for i in range(min(len(a),len(b))): walk(a[i],b[i],path+(str(i),))
            for i in range(len(b),len(a)): issue("missing",path+(str(i),))
            for i in range(len(a),len(b)): issue("extra",path+(str(i),))
        else:
            compared+=1
            if ta!="string": return
            if a.strip() and not b.strip():
                issue("empty",path); return
            pa,pb=placeholders(a),placeholders(b)
            if pa!=pb:
                issue("placeholder_mismatch",path,missing=dict(pa-pb),extra=dict(pb-pa))
            if a==b and len(a.strip())>=8 and any(ch.isalpha() for ch in a):
                issue("possibly_untranslated",path)
    walk(reference,translation)
    totals=Counter(i["type"] for i in issues)
    errors=sum(n for k,n in totals.items() if k not in ("possibly_untranslated","extra"))
    warnings=len(issues)-errors
    return {"kind":"locale","compared":compared,"errors":errors,"warnings":warnings,"counts":dict(totals),
            "issues":issues,"pass":errors==0,
            "limitations":"Exact equal strings and extra keys are warnings. Complex ICU expressions are not fully parsed."}

def rank_fonts(inputs: list[tuple[str, bytes]], *, locales: list[str], sample: str = "") -> dict:
    """Rank actual caller-supplied files; never invent compatible fonts."""
    if not 1 <= len(inputs) <= 20: raise ValueError("Provide 1–20 fonts")
    results=[]
    for filename,data in inputs:
        try: results.append(font_report(data,filename=filename,locales=locales,sample=sample))
        except (ValueError,ImportError) as exc: results.append({"filename":filename,"error":str(exc)})
    results.sort(key=lambda r:("error" in r,-r.get("coverage",0),r.get("filename","").casefold()))
    valid=[r for r in results if "error" not in r]
    return {"kind":"font-rank","fonts":results,"full_matches":sum(bool(r["pass"]) for r in valid),
            "pass":any(r["pass"] for r in valid),"limitations":"Comparison of actual supplied fonts, not a font catalog. Coverage is not shaping or visual quality."}
