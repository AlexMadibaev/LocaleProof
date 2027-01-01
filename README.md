# LocaleProof · by MGS

An offline-first, open-source preflight kit for multilingual websites and design teams. Catch missing Unicode glyphs, broken localization keys, and common overflow issues before release.

**Status:** v0.2.0 — public MVP. No adoption metrics or program acceptance are claimed.

**Live app:** https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site

## Quick start

Python 3.10+ on Windows, macOS or Linux.

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e .
localeproof serve
```

Open http://127.0.0.1:8765. The local dashboard never uploads your fonts or texts to other services. It is a loopback-only development server, not ready for public hosting.

## Commands

```sh
localeproof font YourFont.ttf --locales tg ru kk --text "Ғғ Ӣӣ Ққ Ӯӯ Ҳҳ Ҷҷ" --json
localeproof locale examples/locales/en.json examples/locales/tg.json --json --strict
localeproof rank First.ttf Second.ttf --locales tg ru --json
```

The font check reads Unicode cmap metadata using fontTools (including WOFF2 when Brotli is installed). It reports each missing code point. The initial profiles: English, Russian, Tajik, Kazakh Cyrillic, Uzbek Latin. Alphabet profiles are not complete orthography, glyph shaping, or visual-quality certification. Use exact sample text to validate punctuation or special characters.

Translation check detects missing/extra keys, type changes, empty strings, common placeholders and potentially untranslated equal values. Nested objects and arrays are supported. Extra keys and identical text are warnings; `--strict` fails on warnings. Full ICU MessageFormat parsing is not included.

### Optional website audit

```sh
python -m pip install -e ".[browser]"
playwright install chromium
localeproof website https://your-site.example --widths 390 768 1440 --json
```

The actual page is loaded read-only in fresh isolated browser contexts. The heuristic flags document overflow and clipped text containers at the listed sizes; it can flag deliberately truncated content, and it is not a substitute for manual review. Do not use it on untrusted sites or private pages without authorization. It does not submit forms, log in, or scroll.

### CI integration

```yaml
- run: python -m pip install -e .
- run: localeproof locale locales/en.json locales/tg.json --strict
```

Exit codes: 0 = pass; 1 = findings; 2 = invalid input or tool problem.

## Tests

```sh
python -m unittest discover -s tests -v
```

Synthetic fonts and JSON fixtures are generated for tests; no client files, API keys, bundled proprietary fonts, or analytics are included.

## Roadmap

- Font fallback recommendations from locally available or openly licensed fonts, based on actual coverage.
- Full ICU MessageFormat and placeholder validation, CLDR-based locale profiles.
- Baseline comparison, screenshot artifacts, accessibility checks and framework-specific localization adapters.
- Public feedback, issue templates and reproducible benchmarks before submitting to any open-source support program.

Contributions welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). MIT license.

## Browser-only web app (v0.2.0)

The `browser/` directory contains a standalone static version of the dashboard. It runs the TTF/OTF/WOFF cmap checks and translation comparison directly on the visitor's device (no backend and no file uploads). WOFF2 and website overflow are provided by the Python CLI. Serve this folder with a static HTTP server rather than opening its module scripts as local files. Run `node --test browser/test.mjs` for nine JS tests. The Compare fonts tab ranks actual caller-provided fonts by coverage. A synthetic demonstration font is included, not a customer asset.
