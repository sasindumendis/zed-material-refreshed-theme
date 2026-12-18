# Material Refreshed for [Zed](https://zed.dev/)

A refreshed, accessible take on Material Theme for Zed, with complete syntax highlighting, readable contrast where it matters, and comprehensive support for latest Zed theme capabilities.

## Highlights

- **12 themes** — six Material families (Default, Darker, Deepforest, Lighter, Ocean and Palenight), each in a regular and a High Contrast flavor.
- **Original Material ethos** — panels, tabs and bars stay only a few percent away from the editor background, with quiet borders and scrollbars instead of heavy chrome.
- **Readable inside every pane** — text, icons, muted text, syntax, line numbers, comments, status colors and terminal colors are all checked against every surface they can appear on. Where the original palette fell short for accessibility it is corrected: the Lighter family no longer renders pale blue-gray on near-white (foreground contrast 2.48:1 → 9.24:1, syntax colors darkened to AA), and comments/line numbers that were effectively invisible are lifted just enough to read.
- **High Contrast that is actually high contrast** — comments ≥ 4.5:1, muted text ≥ 5.5:1, syntax colors lifted, stronger borders, focus rings, pane dividers and line numbers.
- **Complete syntax coverage** — every syntax capture documented by Zed, the extra sub-captures used by Zed's built-in grammars, and every style referenced by Zed's default semantic token rules. Types/classes, functions, properties, tags, constants, booleans, attributes, storage/declaration keywords, JSON keys, JSX components and more get their Material palette colors instead of falling back to plain text.
- **Complete terminal palette** — terminal background/foreground plus normal, bright and dim variants for all 8 ANSI colors, with visible black/white on light themes.
- **Current Zed capabilities** — diff hunk colors, minimap thumbs, Vim/Helix mode colors, version control and conflict colors, active search match, panel overlays, indent-guide `accents` and collaboration `players`.

## Theme Variants

| Family | Regular | High Contrast |
| --- | --- | --- |
| Material Refreshed | ✓ | ✓ |
| Material Refreshed Darker | ✓ | ✓ |
| Material Refreshed Deepforest | ✓ | ✓ |
| Material Refreshed Lighter | ✓ | ✓ |
| Material Refreshed Ocean | ✓ | ✓ |
| Material Refreshed Palenight | ✓ | ✓ |

## Install

Once published, open the Extensions view (`cmd-shift-x` / `ctrl-shift-x`), search for **Material Refreshed**, and install it. Then open the theme selector with `cmd-k cmd-t` (`ctrl-k ctrl-t` on Linux/Windows) and choose a Material Refreshed theme.

Or copy the theme file into Zed's local themes directory:

```sh
mkdir -p ~/.config/zed/themes
cp themes/material-refreshed.json ~/.config/zed/themes/
```

On Windows, copy it to `%USERPROFILE%\AppData\Roaming\Zed\themes\`.

Alternatively, run `zed: install dev extension` from the command palette and select this repository.

## Credits

- Original Material Theme design and palette author and contributors.
- [Material Theme for Zed by Codextor](https://github.com/Codextor/zed-material-theme).

See [NOTICE](NOTICE) for the full attribution.

## License

[Apache License 2.0](LICENSE)
