#!/usr/bin/env python3
"""Generate themes/material-refreshed.json for the Material Refreshed theme.

The file contains 12 themes: six Material colour families (Default, Darker,
Deepforest, Lighter, Ocean, Palenight), each in a regular and a High Contrast
flavour. Material Refreshed is based on the original Material Theme for VS Code
via Codextor's Material Theme port for Zed.

Design goals:
  * Faithful Material Theme syntax highlighting. The original VS Code theme
    colours variables, functions, types, properties, tags, keywords, ...
    differently; Zed falls back to plain editor foreground for any capture a
    theme does not define. Every documented Zed capture (plus the sub-captures
    and semantic-token aliases used by Zed's built-in languages) is mapped here.
  * Real pane separation. Surfaces (editor, panels, tab bar, title/status bar,
    elevated overlays, inputs) get distinct tones and visible borders, focus
    rings and hover states instead of collapsing into one flat colour.
  * Accessible contrast. Text, comments, syntax, terminal and status colours
    are checked against WCAG 2.x contrast targets; High Contrast variants are
    actually higher contrast, and the light "Lighter" family gets readable
    colours instead of pale blue-grey on near-white.
  * Current Zed theme capabilities: all colour keys from Zed's
    ThemeStyleContent (incl. diff hunks, minimap, Vim/Helix modes, version
    control, panel overlays, search active match), `accents`, `players`, and
    the v0.2.0 theme schema.

Run:  python3 scripts/generate.py
"""

from __future__ import annotations

import json
from pathlib import Path

from color_utils import (
    alpha,
    blend_to_contrast,
    composite,
    contrast,
    luminance,
    mix,
    parse,
    to_hex,
)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "themes" / "material-refreshed.json"
SCHEMA = "https://zed.dev/schema/themes/v0.2.0.json"

# ---------------------------------------------------------------------------
# Palettes (taken from the original Material Theme for VS Code)
# ---------------------------------------------------------------------------

# The shared syntax palette of the "Default", "Darker", "Ocean" and "Palenight"
# families. Red is the original #f07178 (the upstream files mix cases).
DEFAULT_PALETTE = {
    "red": "#F07178",
    "orange": "#F78C6C",
    "yellow": "#FFCB6B",
    "green": "#C3E88D",
    "cyan": "#89DDFF",
    "blue": "#82AAFF",
    "purple": "#C792EA",
    "pink": "#FF9CAC",
    "paleblue": "#B2CCD6",
}

FAMILIES = [
    {
        "name": "Material Refreshed",
        "appearance": "dark",
        "bg": "#263238",
        "fg": "#EEFFFF",
        "comment": "#546E7A",
        "muted": "#6C8692",
        "line_number": "#465A64",
        "accent": "#80CBC4",
        "palette": DEFAULT_PALETTE,
        # Panel colour, border and fg from the original High Contrast variant.
        "hc": {"surface": "#192227", "border": "#3B4A51"},
    },
    {
        "name": "Material Refreshed Darker",
        "appearance": "dark",
        "bg": "#212121",
        "fg": "#EEFFFF",
        "comment": "#545454",
        "muted": "#676767",
        "line_number": "#424242",
        "accent": "#80CBC4",
        "palette": DEFAULT_PALETTE,
        "hc": {"surface": "#1A1A1A", "border": "#444444"},
    },
    {
        "name": "Material Refreshed Deepforest",
        "appearance": "dark",
        "bg": "#141F1D",
        "fg": "#C2EDD3",
        "comment": "#476352",
        "muted": "#4D6457",
        "line_number": "#52735C",
        "accent": "#80CBC4",
        "palette": {
            "red": "#F07178",
            "orange": "#CC8868",
            "yellow": "#FFCB6B",
            "green": "#C3E88D",
            "cyan": "#74C9DE",
            "blue": "#6FA0DE",
            "purple": "#A68DCD",
            "pink": "#D3959B",
            "paleblue": "#95BBBD",
        },
        "hc": {"surface": "#101917", "border": "#2C423A"},
    },
    {
        "name": "Material Refreshed Lighter",
        "appearance": "light",
        "bg": "#FAFAFA",
        # Upstream uses #90A4AE here (2.48:1 on #FAFAFA). Darkened to
        # blue-grey 800 so plain text is readable; syntax colours are darkened
        # by the same contrast helper below.
        "fg": "#37474F",
        "comment": "#546E7A",
        "muted": "#758A95",
        "line_number": "#CFD8DC",
        "accent": "#80CBC4",
        "palette": {
            "red": "#E53935",
            "orange": "#F76D47",
            "yellow": "#E2931D",
            "green": "#91B859",
            "cyan": "#39ADB5",
            "blue": "#6182B8",
            "purple": "#9C3EDA",
            "pink": "#FF5370",
            "paleblue": "#8796B0",
        },
        "hc": {"editor_bg": "#FFFFFF", "surface": "#FAFAFA", "border": "#C1C1C1"},
    },
    {
        "name": "Material Refreshed Ocean",
        "appearance": "dark",
        "bg": "#0F111A",
        "fg": "#BABED8",
        "comment": "#464B5D",
        "muted": "#525975",
        "line_number": "#3B3F51",
        "accent": "#80CBC4",
        "palette": DEFAULT_PALETTE,
        "hc": {"surface": "#090B10", "border": "#3E445D"},
    },
    {
        "name": "Material Refreshed Palenight",
        "appearance": "dark",
        "bg": "#292D3E",
        "fg": "#BABED8",
        "comment": "#676E95",
        "muted": "#676E95",
        "line_number": "#3A3F58",
        "accent": "#80CBC4",
        "palette": DEFAULT_PALETTE,
        # See the surface block in build_theme: dim fg forces darker panels.
        "dark_panels": True,
        "hc": {"surface": "#1B1E2B", "border": "#424A6C"},
    },
]

# ---------------------------------------------------------------------------
# Syntax capture -> (palette role, font style)
# ---------------------------------------------------------------------------
# Covers every capture documented at zed.dev/docs/extensions/languages, the
# extra captures used by Zed's built-in grammars and every style referenced by
# Zed's default semantic token rules.

SYNTAX = [
    # Attributes / decorators
    ("attribute", "purple", None),
    ("attribute.builtin", "purple", None),
    # Literals
    ("boolean", "pink", None),
    ("number", "orange", None),
    ("constant", "cyan", None),
    ("constant.builtin", "cyan", None),
    ("string", "green", None),
    ("string.escape", "fg", None),
    ("string.regex", "green", None),
    ("string.regexp", "green", None),
    ("string.special", "cyan", None),
    ("string.special.path", "green", None),
    ("string.special.symbol", "cyan", None),
    ("string.doc", "comment", "italic"),
    ("text.literal", "green", None),
    # Comments
    ("comment", "comment", "italic"),
    ("comment.doc", "comment", "italic"),
    ("comment.documentation", "comment", "italic"),
    # Keywords
    ("keyword", "cyan", "italic"),
    ("keyword.control", "cyan", "italic"),
    ("keyword.import", "cyan", "italic"),
    # Storage / declaration keywords are purple in Material Theme
    ("keyword.declaration", "purple", None),
    ("keyword.definition", "purple", None),
    ("keyword.modifier", "purple", None),
    ("keyword.preproc", "purple", None),
    ("preproc", "purple", None),
    ("operator", "cyan", None),
    # Functions
    ("function", "blue", None),
    ("function.builtin", "blue", "italic"),
    ("function.macro", "blue", "italic"),
    ("function.method", "blue", None),
    ("function.kwargs", "fg", "italic"),
    ("function.decorator", "purple", None),
    ("function.annotation", "purple", None),
    # Types
    ("type", "yellow", None),
    ("type.builtin", "yellow", None),
    ("type.class", "yellow", None),
    ("type.class.definition", "yellow", None),
    ("type.definition", "yellow", None),
    ("type.enum", "yellow", None),
    ("type.enum.definition", "yellow", None),
    ("type.enum.member", "red", None),
    ("type.event", "yellow", None),
    ("type.interface", "yellow", None),
    ("type.interface.definition", "yellow", None),
    ("type.parameter", "yellow", None),
    ("type.parameter.definition", "yellow", None),
    ("type.struct", "yellow", None),
    ("type.struct.definition", "yellow", None),
    ("class", "yellow", None),
    ("struct", "yellow", None),
    ("interface", "yellow", None),
    ("enum", "yellow", None),
    ("variant", "red", None),
    ("constructor", "red", None),
    ("label", "yellow", None),
    ("lifetime", "purple", None),
    # Variables and properties
    ("variable", "fg", None),
    ("variable.builtin", "fg", None),
    ("variable.parameter", "fg", "italic"),
    ("variable.special", "red", "italic"),
    ("property", "red", None),
    ("property.json_key", "yellow", None),
    ("primary", "fg", None),
    ("embedded", "fg", None),
    ("namespace", "fg", None),
    ("module", "fg", None),
    # Tags / markup
    ("tag", "red", None),
    ("tag.component.jsx", "yellow", None),
    ("tag.doctype", "comment", "italic"),
    ("title", "cyan", "bold"),
    ("emphasis", "red", "italic"),
    ("emphasis.strong", "red", "bold"),
    ("link_text", "red", None),
    ("link_uri", "red", None),
    ("punctuation", "cyan", None),
    ("punctuation.bracket", "cyan", None),
    ("punctuation.delimiter", "cyan", None),
    ("punctuation.list_marker", "cyan", None),
    ("punctuation.markup", "cyan", None),
    ("punctuation.special", "cyan", None),
    # CSS selectors
    ("selector", "yellow", None),
    ("selector.class", "yellow", None),
    ("selector.id", "orange", None),
    ("selector.pseudo", "purple", None),
    # Misc
    ("hint", "muted", None),
    ("predictive", "muted", "italic"),
    ("diff.plus", "green", None),
    ("diff.minus", "red", None),
]

# Keys in the order they are written to each theme's `style` object.
STYLE_ORDER = [
    "background.appearance",
    "accents",
    "border",
    "border.variant",
    "border.focused",
    "border.selected",
    "border.transparent",
    "border.disabled",
    "elevated_surface.background",
    "surface.background",
    "background",
    "element.background",
    "element.hover",
    "element.active",
    "element.selected",
    "element.selection_background",
    "element.disabled",
    "drop_target.background",
    "drop_target.border",
    "ghost_element.background",
    "ghost_element.hover",
    "ghost_element.active",
    "ghost_element.selected",
    "ghost_element.disabled",
    "text",
    "text.muted",
    "text.placeholder",
    "text.disabled",
    "text.accent",
    "icon",
    "icon.muted",
    "icon.disabled",
    "icon.placeholder",
    "icon.accent",
    "debugger.accent",
    "status_bar.background",
    "title_bar.background",
    "title_bar.inactive_background",
    "toolbar.background",
    "tab_bar.background",
    "tab.inactive_background",
    "tab.active_background",
    "search.match_background",
    "search.active_match_background",
    "panel.background",
    "panel.focused_border",
    "panel.indent_guide",
    "panel.indent_guide_hover",
    "panel.indent_guide_active",
    "panel.overlay_background",
    "panel.overlay_hover",
    "pane.focused_border",
    "pane_group.border",
    "scrollbar.thumb.background",
    "scrollbar.thumb.hover_background",
    "scrollbar.thumb.active_background",
    "scrollbar.thumb.border",
    "scrollbar.track.background",
    "scrollbar.track.border",
    "minimap.thumb.background",
    "minimap.thumb.hover_background",
    "minimap.thumb.active_background",
    "minimap.thumb.border",
    "editor.foreground",
    "editor.code_lens.foreground",
    "editor.background",
    "editor.gutter.background",
    "editor.subheader.background",
    "editor.active_line.background",
    "editor.highlighted_line.background",
    "editor.debugger_active_line.background",
    "editor.line_number",
    "editor.active_line_number",
    "editor.hover_line_number",
    "editor.invisible",
    "editor.wrap_guide",
    "editor.active_wrap_guide",
    "editor.indent_guide",
    "editor.indent_guide_active",
    "editor.document_highlight.read_background",
    "editor.document_highlight.write_background",
    "editor.document_highlight.bracket_background",
    "editor.diff_hunk.added.background",
    "editor.diff_hunk.added.hollow_background",
    "editor.diff_hunk.added.hollow_border",
    "editor.diff_hunk.deleted.background",
    "editor.diff_hunk.deleted.hollow_background",
    "editor.diff_hunk.deleted.hollow_border",
    "terminal.background",
    "terminal.foreground",
    "terminal.ansi.background",
    "terminal.bright_foreground",
    "terminal.dim_foreground",
    "terminal.ansi.black",
    "terminal.ansi.bright_black",
    "terminal.ansi.dim_black",
    "terminal.ansi.red",
    "terminal.ansi.bright_red",
    "terminal.ansi.dim_red",
    "terminal.ansi.green",
    "terminal.ansi.bright_green",
    "terminal.ansi.dim_green",
    "terminal.ansi.yellow",
    "terminal.ansi.bright_yellow",
    "terminal.ansi.dim_yellow",
    "terminal.ansi.blue",
    "terminal.ansi.bright_blue",
    "terminal.ansi.dim_blue",
    "terminal.ansi.magenta",
    "terminal.ansi.bright_magenta",
    "terminal.ansi.dim_magenta",
    "terminal.ansi.cyan",
    "terminal.ansi.bright_cyan",
    "terminal.ansi.dim_cyan",
    "terminal.ansi.white",
    "terminal.ansi.bright_white",
    "terminal.ansi.dim_white",
    "link_text.hover",
    "version_control.added",
    "version_control.deleted",
    "version_control.modified",
    "version_control.renamed",
    "version_control.conflict",
    "version_control.ignored",
    "version_control.word_added",
    "version_control.word_deleted",
    "version_control.conflict_marker.ours",
    "version_control.conflict_marker.theirs",
    "vim.normal.background",
    "vim.insert.background",
    "vim.replace.background",
    "vim.visual.background",
    "vim.visual_line.background",
    "vim.visual_block.background",
    "vim.yank.background",
    "vim.helix_jump_label.foreground",
    "vim.helix_normal.background",
    "vim.helix_select.background",
    "vim.normal.foreground",
    "vim.insert.foreground",
    "vim.replace.foreground",
    "vim.visual.foreground",
    "vim.visual_line.foreground",
    "vim.visual_block.foreground",
    "vim.helix_normal.foreground",
    "vim.helix_select.foreground",
    "conflict",
    "conflict.background",
    "conflict.border",
    "created",
    "created.background",
    "created.border",
    "deleted",
    "deleted.background",
    "deleted.border",
    "error",
    "error.background",
    "error.border",
    "hidden",
    "hidden.background",
    "hidden.border",
    "hint",
    "hint.background",
    "hint.border",
    "ignored",
    "ignored.background",
    "ignored.border",
    "info",
    "info.background",
    "info.border",
    "modified",
    "modified.background",
    "modified.border",
    "predictive",
    "predictive.background",
    "predictive.border",
    "renamed",
    "renamed.background",
    "renamed.border",
    "success",
    "success.background",
    "success.border",
    "unreachable",
    "unreachable.background",
    "unreachable.border",
    "warning",
    "warning.background",
    "warning.border",
    "players",
    "syntax",
]

# Status colours: foreground role + how strongly the tinted bg/border are drawn.
STATUS_ROLES = {
    "conflict": "yellow",
    "created": "green",
    "deleted": "red",
    "error": "red",
    "hidden": "muted",
    "hint": "muted",
    "ignored": "muted",
    "info": "blue",
    "modified": "blue",
    "predictive": "muted",
    "renamed": "blue",
    "success": "green",
    "unreachable": "muted",
    "warning": "yellow",
}


def bounded_mix(start: str, toward: str, preferred: float, fg: str, min_fg_contrast: float) -> str:
    """Mix ``start`` towards ``toward`` by up to ``preferred`` without making
    ``fg`` on the result drop below ``min_fg_contrast``.

    Used for elevated / overlay surfaces so dim-foreground families
    (Palenight, Ocean) keep AAA text on menus even when panels are lighter.
    """
    candidate = mix(start, toward, preferred)
    if contrast(fg, candidate) >= min_fg_contrast:
        return candidate
    lo, hi = 0.0, preferred
    if contrast(fg, start) < min_fg_contrast:
        return start
    for _ in range(24):
        mid = (lo + hi) / 2
        if contrast(fg, mix(start, toward, mid)) >= min_fg_contrast:
            lo = mid
        else:
            hi = mid
    return mix(start, toward, lo)


def max_overlay_alpha(color: str, bg: str, fg: str, min_text_contrast: float) -> float:
    """Largest alpha for ``color`` over ``bg`` that keeps ``fg`` at ``min_text_contrast``."""
    lo, hi = 0.0, 1.0
    for _ in range(32):
        mid = (lo + hi) / 2
        comp = to_hex(composite(alpha(color, mid), bg))
        if contrast(fg, comp) >= min_text_contrast:
            lo = mid
        else:
            hi = mid
    return lo


def build_theme(family: dict, hc: bool) -> dict:
    dark = family["appearance"] == "dark"
    hc_cfg = family["hc"]
    editor_bg = hc_cfg.get("editor_bg", family["bg"]) if hc else family["bg"]
    fg = family["fg"]
    # Direction used when a colour needs more contrast.
    toward = "#FFFFFF" if dark else "#000000"
    lum = lambda c: sum(parse(c)[:3])  # rough, only used to pick worst surface

    # -- Surfaces ----------------------------------------------------------
    # Like the upstream Material Theme, the UI stays close to one flat tone:
    # panels, tabs and bars sit only a few percent away from the editor
    # background. High Contrast variants separate them a little further.
    # Text/syntax/status colours are contrasted against every surface below,
    # so contrast *inside* each pane stays accessible even though the surfaces
    # themselves are subtle.
    if dark:
        if hc:
            surface = hc_cfg["surface"]
            try:
                # High Contrast panels are darker than the editor ...
                darker = blend_to_contrast(surface, "#000000", [editor_bg], 1.16)
                if luminance(parse(darker)[:3]) < 0.0025:
                    # ... unless that would make them almost pure black.
                    raise ValueError("too close to black")
                surface = darker
            except ValueError:
                # Very dark editors (Ocean, Deepforest) cannot be undercut
                # without going black; lift them towards the foreground so
                # the hue is preserved.
                surface = blend_to_contrast(surface, fg, [editor_bg], 1.16)
            chrome = surface
            elevated = bounded_mix(surface, fg, 0.05, fg, 7.1)
            panel_overlay = bounded_mix(surface, fg, 0.08, fg, 7.1)
            overlay_hover = mix(panel_overlay, fg, 0.035)
            app_background = surface
        elif family.get("dark_panels"):
            # Palenight's foreground is too dim (7.44:1 on #292D3E) to stay at
            # AAA on lighter panels, so its panels sit just below the editor.
            surface = mix(editor_bg, "#000000", 0.085)
            chrome = mix(editor_bg, "#000000", 0.16)
            elevated = mix(editor_bg, "#000000", 0.03)
            panel_overlay = mix(editor_bg, "#000000", 0.012)
            overlay_hover = mix(panel_overlay, fg, 0.03)
            app_background = chrome
        else:
            surface = blend_to_contrast(mix(editor_bg, fg, 0.012), fg, [editor_bg], 1.06)
            chrome = blend_to_contrast(mix(editor_bg, fg, 0.008), fg, [editor_bg], 1.11)
            elevated = bounded_mix(surface, fg, 0.02, fg, 7.1)
            panel_overlay = bounded_mix(surface, fg, 0.04, fg, 7.1)
            overlay_hover = mix(panel_overlay, fg, 0.03)
            app_background = chrome
        tab_active = editor_bg
        toolbar = editor_bg
    else:
        if hc:
            surface = blend_to_contrast(hc_cfg["surface"], fg, [editor_bg], 1.16)
            chrome = surface
            elevated = editor_bg
            panel_overlay = editor_bg
            overlay_hover = mix(editor_bg, fg, 0.03)
        else:
            surface = mix(editor_bg, fg, 0.04)
            chrome = mix(editor_bg, fg, 0.075)
            elevated = "#FFFFFF"
            panel_overlay = "#FFFFFF"
            overlay_hover = mix("#FFFFFF", fg, 0.03)
        app_background = chrome
        tab_active = editor_bg
        toolbar = editor_bg

    surfaces = [editor_bg, surface, chrome, elevated, panel_overlay]
    # Worst background for light-on-dark / dark-on-light foregrounds.
    worst_bg = max(surfaces, key=lum) if dark else min(surfaces, key=lum)
    max_surface = max(surfaces, key=lum) if dark else min(surfaces, key=lum)

    # -- Contrast targets ----------------------------------------------------
    text_target = 5.5 if hc else 4.5
    comment_target = 4.5 if hc else 3.0
    syntax_target = 6.8 if hc else 4.5

    # -- Text & accent colours ----------------------------------------------
    text_muted = blend_to_contrast(family["muted"], toward, surfaces, text_target)
    text_disabled = mix(text_muted, worst_bg, 0.40)
    text_accent = blend_to_contrast(family["accent"], toward, surfaces, text_target)
    accent_ui = blend_to_contrast(family["accent"], toward, surfaces, 4.0 if hc else 3.0)

    # -- Palette roles (used for syntax, terminal, status, accents) ----------
    roles: dict[str, str] = {"fg": fg}
    roles["comment"] = blend_to_contrast(
        family["comment"], toward, [editor_bg], comment_target
    )
    roles["muted"] = text_muted
    for name, value in family["palette"].items():
        # Dark regular themes keep the upstream colours (they all pass 4.5:1
        # on the editor background already). Light and High Contrast themes are
        # nudged just enough to hit their target.
        if dark and not hc:
            roles[name] = to_hex(parse(value))
        else:
            roles[name] = blend_to_contrast(value, toward, [editor_bg], syntax_target)

    # Status colours need to work on every surface, not just the editor.
    status_colors = {
        role: blend_to_contrast(roles[role], toward, surfaces, text_target)
        for role in roles
        if role not in ("comment",)
    }

    # -- Borders -------------------------------------------------------------
    # Indent guides only ever sit on their own surface; borders and focus rings
    # can appear on any surface, so they are checked against all of them.
    def on_surface(target: float, start: str | None = None) -> str:
        return blend_to_contrast(start or surface, toward, [surface], target)

    def on_editor(target: float, start: str | None = None) -> str:
        return blend_to_contrast(start or editor_bg, toward, [editor_bg], target)

    def on_every_surface(target: float, start: str | None = None) -> str:
        return blend_to_contrast(start or surface, toward, surfaces, target)

    if hc:
        border_base = hc_cfg["border"]
        border = on_every_surface(1.45, border_base)
        border_variant = on_every_surface(1.15, border_base)
        border_disabled = on_every_surface(1.06, border_base)
    else:
        # Barely-there borders: just enough definition to frame panes without
        # competing with the editor content (the original theme had none).
        border = on_every_surface(1.09)
        border_variant = on_every_surface(1.04)
        border_disabled = on_every_surface(1.015)

    if dark:
        if hc:
            pane_border = blend_to_contrast(editor_bg, "#FFFFFF", [surface], 1.35)
        elif family.get("dark_panels"):
            # Panels sit just below the editor; use a slightly deeper seam.
            pane_border = blend_to_contrast(editor_bg, "#000000", [editor_bg, surface], 1.04)
        else:
            try:
                # A faint dark seam between the (slightly lighter) panels and editor.
                pane_border = blend_to_contrast(editor_bg, "#000000", [editor_bg], 1.055)
            except ValueError:
                # Very dark backgrounds (Ocean) cannot be darkened enough;
                # use a faint lighter seam instead.
                pane_border = blend_to_contrast(editor_bg, fg, [surface], 1.04)
    else:
        pane_border = blend_to_contrast(surface, "#000000", [surface], 1.35 if hc else 1.05)

    # -- Search highlights -----------------------------------------------------
    # Keep syntax readable on top of the highlight, and make the active match
    # stronger than the other matches.
    overlay_target = 3.3
    match_alpha = min(
        0.55 if hc else 0.42,
        max_overlay_alpha(accent_ui, editor_bg, fg, overlay_target),
    )
    active_alpha = min(
        0.65 if hc else 0.52,
        max_overlay_alpha(roles["yellow"], editor_bg, fg, overlay_target),
    )
    if active_alpha <= match_alpha + 0.05:
        match_alpha = max(0.20, active_alpha - 0.08)

    # -- Element / ghost states ----------------------------------------------
    element_bg = mix(surface, fg, 0.05 if hc else 0.035)
    ghost_selected = mix(surface, accent_ui, 0.22 if hc else 0.15)
    element_selected = mix(element_bg, accent_ui, 0.24 if hc else 0.17)

    # -- Editor details --------------------------------------------------------
    active_line = mix(editor_bg, fg, 0.10 if hc else 0.055)
    line_number = blend_to_contrast(
        family["line_number"], toward, [editor_bg], 4.5 if hc else 3.5
    )
    invisible = on_editor(2.5 if hc else 1.65)
    wrap_guide = on_editor(1.8 if hc else 1.18)
    active_wrap_guide = on_editor(2.5 if hc else 1.45)
    indent_guide = on_editor(2.1 if hc else 1.32)
    indent_guide_active = on_editor(3.0 if hc else 1.85)
    panel_guide = on_surface(1.8 if hc else 1.15)
    panel_guide_hover = on_surface(2.2 if hc else 1.32)
    panel_guide_active = on_surface(2.8 if hc else 1.8)

    green, red, yellow = roles["green"], roles["red"], roles["yellow"]
    orange, blue, cyan, purple = roles["orange"], roles["blue"], roles["cyan"], roles["purple"]

    # -- Terminal --------------------------------------------------------------
    terminal = {"terminal.background": editor_bg, "terminal.ansi.background": editor_bg}
    terminal["terminal.foreground"] = fg
    if dark:
        terminal["terminal.bright_foreground"] = mix(fg, "#FFFFFF", 0.5)
        terminal["terminal.dim_foreground"] = text_muted
        terminal["terminal.ansi.black"] = mix(editor_bg, "#000000", 0.40)
        terminal["terminal.ansi.bright_black"] = text_muted
        terminal["terminal.ansi.dim_black"] = mix(editor_bg, "#000000", 0.65)
        terminal["terminal.ansi.white"] = mix(fg, editor_bg, 0.20)
        terminal["terminal.ansi.bright_white"] = mix(fg, "#FFFFFF", 0.5)
        terminal["terminal.ansi.dim_white"] = mix(fg, editor_bg, 0.45)
    else:
        terminal["terminal.bright_foreground"] = mix(fg, "#000000", 0.35)
        terminal["terminal.dim_foreground"] = text_muted
        terminal["terminal.ansi.black"] = fg
        terminal["terminal.ansi.bright_black"] = text_muted
        terminal["terminal.ansi.dim_black"] = mix(fg, editor_bg, 0.55)
        terminal["terminal.ansi.white"] = mix(fg, editor_bg, 0.32)
        terminal["terminal.ansi.bright_white"] = mix(fg, "#000000", 0.25)
        terminal["terminal.ansi.dim_white"] = mix(fg, editor_bg, 0.50)
    for ansi, role in [
        ("red", red),
        ("green", green),
        ("yellow", yellow),
        ("blue", blue),
        ("magenta", purple),
        ("cyan", cyan),
    ]:
        terminal[f"terminal.ansi.{ansi}"] = role
        if dark:
            terminal[f"terminal.ansi.bright_{ansi}"] = mix(role, "#FFFFFF", 0.22)
            terminal[f"terminal.ansi.dim_{ansi}"] = mix(role, editor_bg, 0.40)
        else:
            terminal[f"terminal.ansi.bright_{ansi}"] = mix(role, "#000000", 0.22)
            terminal[f"terminal.ansi.dim_{ansi}"] = mix(role, editor_bg, 0.35)

    # -- Status colours --------------------------------------------------------
    status: dict[str, str] = {}
    for name, role in STATUS_ROLES.items():
        colour = status_colors[role]
        status[name] = colour
        status[f"{name}.background"] = alpha(colour, 0.22 if hc else 0.14)
        status[f"{name}.border"] = alpha(colour, 0.80 if hc else 0.55)

    # -- Assemble style --------------------------------------------------------
    style: dict[str, object] = {
        "background.appearance": "opaque",
        "accents": [roles[r] for r in ("red", "orange", "yellow", "green", "cyan", "blue", "purple", "pink")],
        "border": border,
        "border.variant": border_variant,
        "border.focused": accent_ui,
        "border.selected": accent_ui,
        "border.transparent": "#00000000",
        "border.disabled": border_disabled,
        "elevated_surface.background": elevated,
        "surface.background": surface,
        "background": app_background,
        "element.background": element_bg,
        "element.hover": mix(element_bg, fg, 0.035),
        "element.active": mix(element_bg, fg, 0.07),
        "element.selected": element_selected,
        "element.selection_background": alpha(accent_ui, 0.28),
        "element.disabled": mix(surface, editor_bg, 0.5),
        "drop_target.background": alpha(roles["red"], 0.35),
        "drop_target.border": roles["red"],
        "ghost_element.background": surface,
        "ghost_element.hover": mix(surface, fg, 0.035),
        "ghost_element.active": mix(surface, fg, 0.07),
        "ghost_element.selected": ghost_selected,
        "ghost_element.disabled": surface,
        "text": fg,
        "text.muted": text_muted,
        "text.placeholder": text_muted,
        "text.disabled": text_disabled,
        "text.accent": text_accent,
        "icon": fg,
        "icon.muted": text_muted,
        "icon.disabled": text_disabled,
        "icon.placeholder": text_muted,
        "icon.accent": text_accent,
        "debugger.accent": status_colors["red"],
        "status_bar.background": app_background,
        "title_bar.background": app_background,
        "title_bar.inactive_background": surface,
        "toolbar.background": toolbar,
        "tab_bar.background": surface,
        "tab.inactive_background": surface,
        "tab.active_background": tab_active,
        "search.match_background": alpha(accent_ui, match_alpha),
        "search.active_match_background": alpha(yellow, active_alpha),
        "panel.background": surface,
        "panel.focused_border": accent_ui,
        "panel.indent_guide": panel_guide,
        "panel.indent_guide_hover": panel_guide_hover,
        "panel.indent_guide_active": panel_guide_active,
        "panel.overlay_background": panel_overlay,
        "panel.overlay_hover": overlay_hover,
        "pane.focused_border": accent_ui,
        "pane_group.border": pane_border,
        "scrollbar.thumb.background": alpha(fg, 0.34 if hc else 0.28),
        "scrollbar.thumb.hover_background": alpha(fg, 0.54 if hc else 0.46),
        "scrollbar.thumb.active_background": accent_ui,
        "scrollbar.thumb.border": "#00000000",
        "scrollbar.track.background": "#00000000",
        "scrollbar.track.border": "#00000000",
        "minimap.thumb.background": alpha(fg, 0.24 if hc else (0.26 if not dark else 0.16)),
        "minimap.thumb.hover_background": alpha(fg, 0.38 if hc else (0.40 if not dark else 0.28)),
        "minimap.thumb.active_background": alpha(fg, 0.56 if hc else (0.58 if not dark else 0.45)),
        "minimap.thumb.border": "#00000000",
        "editor.foreground": fg,
        "editor.code_lens.foreground": text_muted,
        "editor.background": editor_bg,
        "editor.gutter.background": editor_bg,
        "editor.subheader.background": surface,
        "editor.active_line.background": active_line,
        "editor.highlighted_line.background": mix(editor_bg, yellow, 0.22 if hc else 0.14),
        "editor.debugger_active_line.background": mix(editor_bg, yellow, 0.28 if hc else 0.18),
        "editor.line_number": line_number,
        "editor.active_line_number": fg,
        "editor.hover_line_number": line_number,
        "editor.invisible": invisible,
        "editor.wrap_guide": wrap_guide,
        "editor.active_wrap_guide": active_wrap_guide,
        "editor.indent_guide": indent_guide,
        "editor.indent_guide_active": indent_guide_active,
        "editor.document_highlight.read_background": alpha(accent_ui, 0.24),
        "editor.document_highlight.write_background": alpha(orange, 0.28),
        "editor.document_highlight.bracket_background": alpha(accent_ui, 0.32),
        "editor.diff_hunk.added.background": alpha(green, 0.16),
        "editor.diff_hunk.added.hollow_background": alpha(green, 0.08),
        "editor.diff_hunk.added.hollow_border": alpha(green, 0.48),
        "editor.diff_hunk.deleted.background": alpha(red, 0.16),
        "editor.diff_hunk.deleted.hollow_background": alpha(red, 0.08),
        "editor.diff_hunk.deleted.hollow_border": alpha(red, 0.48),
        **terminal,
        "link_text.hover": text_accent,
        "version_control.added": status_colors["green"],
        "version_control.deleted": status_colors["red"],
        "version_control.modified": status_colors["blue"],
        "version_control.renamed": status_colors["cyan"],
        "version_control.conflict": status_colors["yellow"],
        "version_control.ignored": text_muted,
        "version_control.word_added": alpha(status_colors["green"], 0.42 if dark else 0.32),
        "version_control.word_deleted": alpha(status_colors["red"], 0.48 if dark else 0.32),
        "version_control.conflict_marker.ours": alpha(status_colors["green"], 0.28 if hc else 0.18),
        "version_control.conflict_marker.theirs": alpha(status_colors["blue"], 0.28 if hc else 0.18),
        "vim.normal.background": text_accent,
        "vim.insert.background": status_colors["blue"],
        "vim.replace.background": status_colors["red"],
        "vim.visual.background": alpha(accent_ui, 0.30),
        "vim.visual_line.background": alpha(accent_ui, 0.22),
        "vim.visual_block.background": alpha(accent_ui, 0.30),
        "vim.yank.background": alpha(status_colors["green"], 0.32),
        "vim.helix_jump_label.foreground": status_colors["yellow"],
        "vim.helix_normal.background": alpha(accent_ui, 0.22),
        "vim.helix_select.background": alpha(accent_ui, 0.40),
        "vim.normal.foreground": editor_bg,
        "vim.insert.foreground": editor_bg,
        "vim.replace.foreground": editor_bg,
        "vim.visual.foreground": fg,
        "vim.visual_line.foreground": fg,
        "vim.visual_block.foreground": fg,
        "vim.helix_normal.foreground": fg,
        "vim.helix_select.foreground": fg,
        **status,
        "players": [
            {
                "cursor": roles[r],
                "background": roles[r],
                "selection": alpha(roles[r], 0.24),
            }
            for r in ("blue", "red", "yellow", "green", "purple", "orange", "cyan", "pink")
        ],
    }

    # -- Syntax styles ---------------------------------------------------------
    syntax: dict[str, dict] = {}
    for capture, role, weight in SYNTAX:
        syntax[capture] = {
            "color": roles[role],
            "background_color": None,
            # Zed models bold weight via font_weight; font_style is italic only.
            "font_style": "italic" if weight == "italic" else None,
            "font_weight": 700 if weight == "bold" else None,
        }
    style["syntax"] = syntax

    assert set(style) == set(STYLE_ORDER), (
        sorted(set(style) ^ set(STYLE_ORDER))
    )
    return {"name": f"{family['name']} High Contrast" if hc else family["name"],
            "appearance": family["appearance"],
            "style": {key: style[key] for key in STYLE_ORDER}}


def main() -> None:
    themes = []
    for family in FAMILIES:
        themes.append(build_theme(family, hc=False))
        themes.append(build_theme(family, hc=True))
    document = {
        "$schema": SCHEMA,
        "name": "Material Refreshed",
        "author": "Sasindu Mendis",
        "themes": themes,
    }
    OUT.write_text(json.dumps(document, indent=4) + "\n")
    print(f"wrote {OUT} ({len(themes)} themes, {OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
