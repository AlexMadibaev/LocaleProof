# Run your first LocaleProof check in about a minute

Choose a workflow rather than installing anything you do not need.

## Designers: check your actual text and font

1. Open the [working Tajik font comparison](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=tajik). The example shows two unmodified OFL font files: Fira Sans Regular is 70/70; Unbounded is 58/70 for the Tajik alphabet.
2. To check **only** your actual copy, clear language presets, enter sample text such as `Салом, ҷаҳон!`, and click **Compare fonts** again. Alternatively select your own exact font file(s), keep relevant language presets for alphabet coverage, and enter the full intended copy.
3. Inspect missing code points, then inspect a rendered title or page visually before export. The result only checks the font's Unicode character map, not fallback, shaping, weight selection in your editor, spacing, or visual quality.

No files or pasted text are uploaded by the browser checker. For WOFF2, use the [Python CLI](../README.md#quick-start). Do not share confidential client files in issue reports. Reports can contain font filenames, missing characters, translation key paths and placeholder names; screenshots can also show pasted text. Before sharing either, reproduce the issue with synthetic data rather than posting raw client diagnostics.

## Developers: find one real kind of error

- [Broken example](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=translations): `{name}` in the source becomes `{{name}}` in the target. Result: one placeholder mismatch.
- [Fixed example](https://localeproof-mgs-preview.alexandr-madibaev.chatgpt.site/?demo=translations-fixed): same variables in both languages. Result: pass.
- To try your own data, open **Translations**, choose reference and translated JSON files or paste them, and click **Compare JSON**. If your format contains unordered arrays of records identified by ID, use the [normalization recipe](keyed-catalogs.md) first.

## Put it in a repository

Copy [the two-job GitHub Actions template](../examples/github-actions/localeproof.yml) into `.github/workflows/localeproof.yml`. Edit the two translation paths and font path. Replace `tg` and the sample with the language and text you actually support (or remove the font job if not needed). It uses the reviewed v0.3.0 commit, with read-only repository permissions, and runs on pushes and PRs. Test first on a branch: break one placeholder in a synthetic test file, confirm a failing translation job, restore the placeholder, and confirm success. Do the same using a deficient vs complete licensed font fixture if adding font checks. If warnings are expected, start without strict mode and review reports before enforcing them.

Both v0.3.0 Actions print diagnostic JSON to the workflow log. GitHub Actions logs are public in public repositories; use only public or synthetic fixtures and sample text there. Read-only repository permissions do not make these logs private.

## Tell us what works

If you have tried LocaleProof in your project, please share what format and language you used, which check helped, and what remains difficult. A minimal synthetic example or a screenshot of that example is helpful, not required. [Send feedback or report an issue](https://github.com/AlexMadibaev/LocaleProof/issues/new/choose).
