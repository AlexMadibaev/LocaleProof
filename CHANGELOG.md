# Changelog

## 0.1.0 — initial MVP
- Font cmap coverage for five locale profiles and exact sample text.
- Nested JSON localization diff, placeholder and empty-value checks.
- Local dashboard with JSON report download.
- CLI, optional Playwright website heuristic, documentation and GitHub Actions tests.

## 0.2 preview — browser dashboard
- Client-side font parsing for TTF/OTF/WOFF and real synthetic demo.
- Client-side strict JSON comparison and report downloads.
- Added 8 JavaScript tests and CI browser-core job; private preview visually verified.

## 0.2.1
- Reusable GitHub Actions localization check with strict mode.
- Package build and validation workflow, installation metadata.
- Actual browser screenshots, demo GIF, issue templates and clearer onboarding.

## 0.2.2
- Fix false passes when named variables switch between single, double and dollar braces.
- Preserve syntax in missing/extra reports, while ignoring supported whitespace.
- Add matching English–Tajik regression fixtures, tests and Action checks.

## 0.3.0
- Add reproducible real Tajik font comparison with unmodified original OFL font files and licenses.
- Add public share links for named demos; user files and text are never encoded in links.
- Show exact missing glyphs in ranking report.
- Add reusable font coverage GitHub Action and regression tests against both real fonts.

## Unreleased
- Add an explicit keyed-catalog normalization helper, usage recipe and synthetic tests for reordered translation records.
- Keep positional comparison for regular arrays; refuse duplicate or missing record IDs and never overwrite source files.
