# LocaleProof · by MGS

[![CI](https://github.com/AlexMadibaev/LocaleProof/actions/workflows/ci.yml/badge.svg)](https://github.com/AlexMadibaev/LocaleProof/actions/workflows/ci.yml) · [Русский](README.ru.md) · MIT

An offline-first, open-source preflight kit for multilingual websites and design teams. Catch missing Unicode glyphs, broken localization keys, and common overflow issues before release.

**Status:** public beta. Designed for designers and developers shipping in Central Asian languages.

[**Try the free browser demo →**](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/) · [Report an issue →](https://github.com/AlexMadibaev/LocaleProof/issues/new/choose)

![Actual LocaleProof demo: font coverage, font comparison, and translation checks](docs/media/demo.gif)

**Why?** A font that supports Russian can still lack Tajik characters such as Ғғ, Ӣӣ, Ққ, Ӯӯ, Ҳҳ and Ҷҷ. Catch this before exporting a layout or releasing a website. The default demo uses synthetic fonts, and the optional real case uses original OFL 1.1 Google Fonts (licenses included), never customer materials.

[![Real font coverage results for Tajik](docs/media/tajik-case.png)](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=tajik)

**Try a real Tajik case:** [Unbounded vs. Fira Sans](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=tajik) · [broken variable](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=translations) · [fixed variable](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=translations-fixed). Against the exact original files, Fira Sans covers 70/70 Tajik alphabet characters, while Unbounded covers 58/70. The comparison reports the missing twelve characters. [Font sources and OFL licenses](browser/fonts/SOURCES.md). Public demo links never include user files or pasted content.

[Font coverage](docs/media/font-coverage.jpg) · [Font comparison](docs/media/compare-fonts.jpg) · [Translation check](docs/media/translations.jpg)

**Live app:** https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site

[**First check in about a minute**](docs/first-check.md) · [Copy the GitHub Actions template](examples/github-actions/localeproof.yml)

## Quick start

For designers, the [browser demo](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/) needs no installation. For the CLI and local dashboard, use Python 3.10+ on Windows, macOS or Linux. Install the published wheel directly (no Git required; internet is needed for dependencies):

```sh
python -m pip install https://github.com/AlexMadibaev/LocaleProof/releases/download/v0.3.0/localeproof-0.3.0-py3-none-any.whl
localeproof --version
localeproof serve
```

The [release assets](https://github.com/AlexMadibaev/LocaleProof/releases/tag/v0.3.0) also include the source distribution. Both packages were built by CI on the tagged commit; the wheel was smoke-tested on Linux Python 3.13 without Git on PATH.

For development and the bundled examples, clone the repository or extract the source archive first:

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

**Uzbek 2027 preview (master source):** use the opt-in `uz-2027` profile to check 57 code points, including Ğğ, Öö, Şş and Çç. The alphabet revision in [Law O‘RQ-1184, article 1](https://www.lex.uz/docs/8548754) is scheduled to enter into force on 22 April 2027. Existing `uz` remains the original broad 54-code-point profile; select both for mixed legacy/new material or add exact sample text. This checks cmap coverage, not spelling or legal compliance. The pinned v0.3.0 release is unchanged; the new option requires the development source.

Translation check detects missing/extra keys, type changes, empty strings, common placeholders and potentially untranslated equal values. Nested objects and arrays are supported. Extra keys and identical text are warnings; `--strict` fails on warnings. Delimiter types such as `{name}`, `{{name}}` and `${name}` are distinguished; a changed delimiter is reported as a placeholder mismatch. Full ICU MessageFormat parsing is not included.

For translation exports with unordered `id`/`translation` records, use the [keyed-catalog recipe](docs/keyed-catalogs.md) to normalize before comparing. Ordinary arrays retain their positional semantics.

### Optional website audit

```sh
python -m pip install -e ".[browser]"
playwright install chromium
localeproof website https://your-site.example --widths 390 768 1440 --json
```

The actual page is loaded read-only in fresh isolated browser contexts. The heuristic flags document overflow and clipped text containers at the listed sizes; it can flag deliberately truncated content, and it is not a substitute for manual review. Do not use it on untrusted sites or private pages without authorization. It does not submit forms, log in, or scroll.

### CI integration

Run checks on every pull request. The reusable action is available from the v0.3.0 release; pin its reviewed commit for extra supply-chain assurance.

```yaml
name: Localization check
on: [pull_request, push]
permissions:
  contents: read
jobs:
  localization:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: AlexMadibaev/LocaleProof@v0.3.0
        with:
          reference: locales/en.json
          translation: locales/tg.json
          strict: 'true'
```

Add font coverage as a separate CI gate:
```yaml
- uses: AlexMadibaev/LocaleProof/actions/font@v0.3.0
  with:
    font: assets/fonts/Brand.ttf
    locales: tg kk
    sample: Ғғ Ӣӣ Ққ Ӯӯ Ҳҳ Ҷҷ
```

Or install the released Python CLI and run it directly.

Exit codes: 0 = pass; 1 = findings; 2 = invalid input or tool problem.

## Tests

```sh
python -m unittest discover -s tests -v
```

Synthetic fixtures and two original SIL OFL fonts are used in tests. No client files, API keys, proprietary fonts or analytics are included.

## Roadmap

- Font fallback recommendations from locally available or openly licensed fonts, based on actual coverage.
- Full ICU MessageFormat and placeholder validation, CLDR-based locale profiles.
- Baseline comparison, screenshot artifacts, accessibility checks and framework-specific localization adapters.
- Public feedback, issue templates and reproducible benchmarks before submitting to any open-source support program.

Contributions welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). MIT license.

## Browser-only web app (v0.3.0)

The `browser/` directory contains a standalone static version of the dashboard. It runs the TTF/OTF/WOFF cmap checks and translation comparison directly on the visitor's device (no backend and no file uploads). WOFF2 and website overflow are provided by the Python CLI. Serve this folder with a static HTTP server rather than opening its module scripts as local files. Run `node --test browser/test.mjs` for twelve JS tests. The Compare fonts tab ranks actual caller-provided fonts by coverage. Synthetic demonstration fonts and original OFL samples are included, never customer assets.
