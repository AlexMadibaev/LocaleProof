# Verification — 2027-01-01

- Python 3.13: 18/18 unit and HTTP endpoint tests passed, including TTF, WOFF and WOFF2 with the installed Brotli extension.
- Python 3.12: 17 passed, WOFF2 skipped because Brotli was unavailable in that interpreter. The declared dependency installs it on supported systems.
- Real DejaVu Sans TTF: the combined Tajik, Russian and Kazakh coverage check found 92 of 92 required codepoints.
- Sample English → Tajik locales: 5 matched values, 0 errors, 0 warnings; strict exit 0.
- JavaScript syntax check and Python wheel build succeeded.
- Full browser smoke test was attempted but could not launch Chromium (local binary absent; browser download denied). The website-audit CLI exits with a useful message in that situation. Browser interaction, responsive visual layout and website-audit heuristic must still be verified on a machine with Chromium; the automated script is included.
- GitHub Actions configuration provided but not run remotely, repository not yet published. No public deployment, external adoption, or application submitted.

## Browser-only preview (v0.2)
- 8/8 JavaScript tests passed, including strict duplicate-key detection and font cmap coverage.
- Compressed WOFF synthetic fixture checked successfully with the browser-compatible decompression code.
- DejaVu Sans TTF checked by JavaScript parser: 92/92 combined Tajik/Russian/Kazakh codepoints, matching Python.
- Real Chromium local Sites preview: sample font correctly reports 52/122 (42.62%) and 70 missing Tajik glyphs; language selector and text synchronized after the fix, changing to English only and clearing sample returns 52/52, PASS. Translation sample yields 2 errors and 1 warning: missing contact key, missing placeholder, possibly untranslated CTA.
- Standalone private browser dashboard uses actual TTF/OTF/WOFF data and JSON in the browser; WOFF2 remains supported via Python CLI. Website overflow CLI still requires independent runtime verification. No external uploaded user files, adoption numbers, or application submission.

## v0.2.0 public MVP checks
- Added rank command and browser comparison against real candidate files, with synthetic demonstration fixtures. 19 Python and 9 JS tests passed.
- Public site contains only original code, synthetic fonts, source archive and docs; no client assets or credentials.

## v0.2.2 placeholder syntax fix
- Reproduced v0.2.1 false passes when {name} was changed into {{name}} or ${name}.
- Python and JavaScript now preserve delimiter types and occurrence counts, while accepting whitespace within an otherwise identical supported placeholder.
- 20 Python tests and 10 JavaScript tests passed locally. The CLI returned exit 1 for the incorrect EN→TG fixture and exit 0 for the corrected fixture.
- Scope remains basic placeholder consistency, not full ICU or templating-language validation.

## v0.3.0 release checks
- Exact unmodified Google Fonts binaries verified by upstream blob SHA. Fira Sans 70/70, Unbounded 58/70 Tajik characters including the six missing pairs. Original OFL notices are included; the project MIT license does not cover those fonts.
- 21 Python and 12 JavaScript tests passed, including the real font files and allowlisted public demo IDs. CLI exit codes: 1 (Unbounded), 0 (Fira Sans).
- Public demo links contain only fixed scenario identifiers, not user-provided paths, font data, or translation content.
