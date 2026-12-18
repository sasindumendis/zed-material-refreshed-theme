# Repository instructions

Zed theme extension. `themes/material-refreshed.json` is generated; never edit it by hand.

## Commands

- `python3 scripts/generate.py` — rebuild `themes/material-refreshed.json`.
- `python3 scripts/validate.py` — validate key/capture coverage, WCAG contrast, subtlety bounds and High Contrast strength; prints a summary and exits non-zero on failures.
- Python 3.9+ standard library only; there is no package manager, build or test runner. Run from the repo root (scripts resolve paths from `__file__` and import `color_utils.py` from `scripts/`).
- After editing `scripts/generate.py` or `scripts/color_utils.py`, run `generate.py` then `validate.py`.

## Structure and invariants

- `scripts/generate.py` holds the source of truth: `FAMILIES` (palette, base colors and High Contrast surface config), `SYNTAX` (capture -> palette role + italic/bold), `STYLE_ORDER`, and `build_theme`. `main()` asserts generated style keys exactly equal `STYLE_ORDER`.
- `scripts/validate.py` mirror-checks the canonical Zed v0.2.0 key list (`COLOR_KEYS` / `NON_COLOR_KEYS`) and capture lists (`DOC_CAPTURES`, `SEMANTIC_STYLES`, `EXTRA_CAPTURES`). Adding or renaming a style key or capture requires updating both scripts; unknown or missing entries fail.
- Output must be exactly 12 themes: six families (Default, Darker, Deepforest, Lighter, Ocean, Palenight) × regular/High Contrast (10 dark, 2 light).
- Regular themes intentionally keep subtle surfaces/borders; High Contrast variants must be measurably higher contrast than their base across syntax, comments, muted text, line numbers, borders, surfaces and pane borders. Don't loosen validator thresholds just to make a change pass.
- `scripts/color_utils.py` contains the shared color/contrast helpers (`blend_to_contrast` nudges palette colors to contrast targets).
- `extension.toml` is hand-maintained. Bump `version` for releases; don't change the extension `id` (`material-refreshed-theme`). `authors` keeps Codextor for attribution.

## Provenance and licensing

- Keep Apache-2.0 (`LICENSE`) and `NOTICE`. The palette values and theme base colors derive from Codextor's `zed-material-theme` repo (https://github.com/Codextor/zed-material-theme, Apache-2.0; `LICENSE` is byte-identical to upstream).
- Mattia Astorino's original `material-theme/vsc-material-theme` repository no longer exists at that URL (it redirects to the successor Vira Theme). Treat it as historical design inspiration only, not a live upstream source.
- No upstream logos or preview screenshots are redistributed in this repo.
