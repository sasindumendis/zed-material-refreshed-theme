#!/usr/bin/env python3
"""Validate themes/material-refreshed.json.

Checks, per theme:
  * Zed theme v0.2.0 + current ThemeStyleContent/Vim/diff/minimap keys present
  * every documented Zed syntax capture, semantic-token style and commonly
    used grammar sub-capture has a style
  * colour syntax, opaque surfaces, no forgotten keys
  * WCAG 2.x contrast targets for text, muted text, line numbers, comments,
    syntax, status colours, terminal colours and UI borders / focus rings
  * state separation (hover vs idle, active vs inactive tab, scrollbar
    thumb states, search match vs active match, ...)
  * High Contrast variants really are higher contrast than their base variant

Run:  python3 scripts/validate.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from color_utils import (
    composite,
    contrast,
    is_hex_color,
    parse,
    to_hex,
)

ROOT = Path(__file__).resolve().parent.parent
THEME_FILE = ROOT / "themes" / "material-refreshed.json"

# ---------------------------------------------------------------------------
# Canonical key lists
# ---------------------------------------------------------------------------

# Mirrors ThemeColorsContent + StatusColorsContent in Zed's
# crates/settings_content/src/theme.rs (Zed 1.31 / main, Dec 2026).
COLOR_KEYS = [
    "border", "border.variant", "border.focused", "border.selected",
    "border.transparent", "border.disabled", "elevated_surface.background",
    "surface.background", "background", "element.background", "element.hover",
    "element.active", "element.selected", "element.disabled",
    "element.selection_background", "drop_target.background",
    "drop_target.border", "ghost_element.background", "ghost_element.hover",
    "ghost_element.active", "ghost_element.selected", "ghost_element.disabled",
    "text", "text.muted", "text.placeholder", "text.disabled", "text.accent",
    "icon", "icon.muted", "icon.disabled", "icon.placeholder", "icon.accent",
    "debugger.accent", "status_bar.background", "title_bar.background",
    "title_bar.inactive_background", "toolbar.background", "tab_bar.background",
    "tab.inactive_background", "tab.active_background", "search.match_background",
    "search.active_match_background", "panel.background", "panel.focused_border",
    "panel.indent_guide", "panel.indent_guide_hover", "panel.indent_guide_active",
    "panel.overlay_background", "panel.overlay_hover", "pane.focused_border",
    "pane_group.border", "scrollbar.thumb.background",
    "scrollbar.thumb.hover_background", "scrollbar.thumb.active_background",
    "scrollbar.thumb.border", "scrollbar.track.background",
    "scrollbar.track.border", "minimap.thumb.background",
    "minimap.thumb.hover_background", "minimap.thumb.active_background",
    "minimap.thumb.border", "editor.foreground", "editor.code_lens.foreground",
    "editor.background", "editor.gutter.background", "editor.subheader.background",
    "editor.active_line.background", "editor.highlighted_line.background",
    "editor.debugger_active_line.background", "editor.line_number",
    "editor.active_line_number", "editor.hover_line_number", "editor.invisible",
    "editor.wrap_guide", "editor.active_wrap_guide", "editor.indent_guide",
    "editor.indent_guide_active", "editor.document_highlight.read_background",
    "editor.document_highlight.write_background",
    "editor.document_highlight.bracket_background",
    "editor.diff_hunk.added.background", "editor.diff_hunk.added.hollow_background",
    "editor.diff_hunk.added.hollow_border", "editor.diff_hunk.deleted.background",
    "editor.diff_hunk.deleted.hollow_background",
    "editor.diff_hunk.deleted.hollow_border", "terminal.background",
    "terminal.foreground", "terminal.ansi.background", "terminal.bright_foreground",
    "terminal.dim_foreground", "terminal.ansi.black", "terminal.ansi.bright_black",
    "terminal.ansi.dim_black", "terminal.ansi.red", "terminal.ansi.bright_red",
    "terminal.ansi.dim_red", "terminal.ansi.green", "terminal.ansi.bright_green",
    "terminal.ansi.dim_green", "terminal.ansi.yellow", "terminal.ansi.bright_yellow",
    "terminal.ansi.dim_yellow", "terminal.ansi.blue", "terminal.ansi.bright_blue",
    "terminal.ansi.dim_blue", "terminal.ansi.magenta", "terminal.ansi.bright_magenta",
    "terminal.ansi.dim_magenta", "terminal.ansi.cyan", "terminal.ansi.bright_cyan",
    "terminal.ansi.dim_cyan", "terminal.ansi.white", "terminal.ansi.bright_white",
    "terminal.ansi.dim_white", "link_text.hover", "version_control.added",
    "version_control.deleted", "version_control.modified",
    "version_control.renamed", "version_control.conflict",
    "version_control.ignored", "version_control.word_added",
    "version_control.word_deleted", "version_control.conflict_marker.ours",
    "version_control.conflict_marker.theirs", "vim.normal.background",
    "vim.insert.background", "vim.replace.background", "vim.visual.background",
    "vim.visual_line.background", "vim.visual_block.background",
    "vim.yank.background", "vim.helix_jump_label.foreground",
    "vim.helix_normal.background", "vim.helix_select.background",
    "vim.normal.foreground", "vim.insert.foreground", "vim.replace.foreground",
    "vim.visual.foreground", "vim.visual_line.foreground",
    "vim.visual_block.foreground", "vim.helix_normal.foreground",
    "vim.helix_select.foreground", "conflict", "conflict.background",
    "conflict.border", "created", "created.background", "created.border",
    "deleted", "deleted.background", "deleted.border", "error", "error.background",
    "error.border", "hidden", "hidden.background", "hidden.border", "hint",
    "hint.background", "hint.border", "ignored", "ignored.background",
    "ignored.border", "info", "info.background", "info.border", "modified",
    "modified.background", "modified.border", "predictive", "predictive.background",
    "predictive.border", "renamed", "renamed.background", "renamed.border",
    "success", "success.background", "success.border", "unreachable",
    "unreachable.background", "unreachable.border", "warning", "warning.background",
    "warning.border",
]
NON_COLOR_KEYS = ["background.appearance", "accents", "players", "syntax"]

# Captures documented at https://zed.dev/docs/extensions/languages#syntax-highlighting
DOC_CAPTURES = [
    "attribute", "boolean", "comment", "comment.doc", "constant",
    "constant.builtin", "constructor", "embedded", "emphasis", "emphasis.strong",
    "enum", "function", "hint", "keyword", "label", "link_text", "link_uri",
    "number", "operator", "predictive", "preproc", "primary", "property",
    "punctuation", "punctuation.bracket", "punctuation.delimiter",
    "punctuation.list_marker", "punctuation.special", "string", "string.escape",
    "string.regex", "string.special", "string.special.symbol", "tag",
    "tag.doctype", "text.literal", "title", "type", "type.builtin", "variable",
    "variable.special", "variable.parameter", "variant",
]

# Style names referenced by assets/settings/default_semantic_token_rules.json
SEMANTIC_STYLES = [
    "attribute", "class", "comment", "comment.doc", "comment.documentation",
    "constant", "constant.builtin", "enum", "function", "function.annotation",
    "function.builtin", "function.decorator", "function.macro", "function.method",
    "interface", "keyword", "keyword.modifier", "label", "module", "namespace",
    "number", "operator", "property", "string", "string.doc", "string.regexp",
    "struct", "type", "type.class", "type.class.definition", "type.definition",
    "type.enum", "type.enum.definition", "type.enum.member", "type.event",
    "type.interface", "type.interface.definition", "type.parameter",
    "type.parameter.definition", "type.struct", "type.struct.definition",
    "variable", "variable.builtin", "variable.parameter", "variant",
]

# Sub-captures emitted by Zed's built-in grammars (rust, python, tsx, ...) that
# are intentionally styled differently from their parent capture.
EXTRA_CAPTURES = [
    "attribute.builtin", "constant.builtin", "diff.minus", "diff.plus",
    "function.annotation", "function.decorator", "function.kwargs",
    "function.macro", "function.method", "keyword.control",
    "keyword.declaration", "keyword.definition", "keyword.import",
    "keyword.modifier", "keyword.preproc", "lifetime", "module", "namespace",
    "property.json_key", "punctuation.markup", "selector", "selector.class",
    "selector.id", "selector.pseudo", "string.doc", "string.regexp",
    "string.special.path", "tag.component.jsx", "variable.builtin",
]

SURFACE_KEYS = [
    "background", "surface.background", "elevated_surface.background",
    "panel.background", "panel.overlay_background", "tab_bar.background",
    "tab.inactive_background", "title_bar.background", "status_bar.background",
]

STATUS_BASES = [
    "conflict", "created", "deleted", "error", "hidden", "hint", "ignored",
    "info", "modified", "predictive", "renamed", "success", "unreachable",
    "warning",
]

COMMENT_CAPTURES = {
    "comment", "comment.doc", "comment.documentation", "string.doc", "tag.doctype",
}

TERMINAL_CHROMATIC = ["red", "green", "yellow", "blue", "magenta", "cyan"]


def alpha_of(color: str) -> float:
    return parse(color)[3]


def is_opaque(color: str) -> bool:
    return alpha_of(color) >= 0.9995


def check_theme(theme: dict, errors: list, stats: dict) -> None:
    name = theme.get("name", "<unnamed>")
    hc = name.endswith("High Contrast")

    def err(message: str) -> None:
        errors.append(f"[{name}] {message}")

    def need(fg_key: str, bg_key: str, target: float, label: str = "") -> float:
        fg, bg = st.get(fg_key), st.get(bg_key)
        if not isinstance(fg, str) or not isinstance(bg, str):
            return 0.0
        ratio = contrast(fg, bg)
        if ratio < target:
            err(
                f"{label or fg_key + ' on ' + bg_key}: contrast {ratio:.2f} < {target:.2f}"
                f" ({fg} on {bg})"
            )
        return ratio

    appearance = theme.get("appearance")
    if appearance not in ("dark", "light"):
        err(f"invalid appearance {appearance!r}")
    st = theme.get("style")
    if not isinstance(st, dict):
        err("missing style object")
        return

    # -- Keys ---------------------------------------------------------------
    expected_keys = set(COLOR_KEYS) | set(NON_COLOR_KEYS)
    missing = expected_keys - set(st)
    extra = set(st) - expected_keys
    if missing:
        err(f"missing style keys: {sorted(missing)}")
    if extra:
        err(f"unknown style keys: {sorted(extra)}")

    # -- Colours ------------------------------------------------------------
    for key in COLOR_KEYS:
        if key not in st:
            continue
        value = st[key]
        if not isinstance(value, str) or not is_hex_color(value):
            err(f"{key}: invalid color {value!r}")

    if st.get("background.appearance") not in ("opaque", "transparent", "blurred"):
        err("background.appearance must be opaque/transparent/blurred")

    accents = st.get("accents")
    if not isinstance(accents, list) or not accents:
        err("accents must be a non-empty list")
    else:
        for i, c in enumerate(accents):
            if not isinstance(c, str) or not is_hex_color(c) or not is_opaque(c):
                err(f"accents[{i}] invalid: {c!r}")

    players = st.get("players")
    if not isinstance(players, list) or len(players) < 2:
        err("players must contain at least two player colours")
    else:
        for i, p in enumerate(players):
            if not isinstance(p, dict):
                err(f"players[{i}] is not an object")
                continue
            for field in ("cursor", "background", "selection"):
                value = p.get(field)
                if not isinstance(value, str) or not is_hex_color(value):
                    err(f"players[{i}].{field} invalid: {value!r}")
            sel = p.get("selection")
            if isinstance(sel, str) and is_hex_color(sel):
                if not 0.1 <= alpha_of(sel) <= 0.5:
                    err(f"players[{i}].selection alpha should be 0.1..0.5")

    if any(not isinstance(k, str) or not k.strip() for k in st.get("syntax", {})):
        err("syntax contains an empty capture name")

    # -- Syntax coverage ------------------------------------------------------
    syntax = st.get("syntax")
    if not isinstance(syntax, dict) or not syntax:
        err("missing syntax styles")
        return
    required_captures = set(DOC_CAPTURES) | set(SEMANTIC_STYLES) | set(EXTRA_CAPTURES)
    missing_captures = required_captures - set(syntax)
    if missing_captures:
        err(f"missing syntax captures: {sorted(missing_captures)}")

    # -- Surface assumptions --------------------------------------------------
    editor_bg = st["editor.background"]
    if not is_opaque(editor_bg):
        err("editor.background must be opaque")
    surfaces: list[str] = []
    for key in SURFACE_KEYS:
        value = st[key]
        if not is_opaque(value):
            err(f"{key} must be opaque (surfaces cannot rely on alpha)")
        if value not in surfaces:
            surfaces.append(value)

    # -- Text -----------------------------------------------------------------
    need("editor.foreground", "editor.background", 7.0)
    for key in ("text", "icon"):
        for bg in surfaces:
            ratio = contrast(st[key], bg)
            if ratio < 7.0:
                err(f"{key} on {bg}: contrast {ratio:.2f} < 7.00")
    muted_target = 5.5 if hc else 4.5
    for key in ("text.muted", "text.placeholder", "icon.muted", "icon.placeholder"):
        for bg in surfaces:
            ratio = contrast(st[key], bg)
            if ratio < muted_target:
                err(f"{key} on {bg}: contrast {ratio:.2f} < {muted_target:.2f}")
    for key in ("text.accent", "icon.accent", "link_text.hover"):
        for bg in surfaces:
            ratio = contrast(st[key], bg)
            if ratio < muted_target:
                err(f"{key} on {bg}: contrast {ratio:.2f} < {muted_target:.2f}")
    if contrast(st["text.disabled"], st["background"]) >= contrast(st["text.muted"], st["background"]):
        err("text.disabled should be less prominent than text.muted")

    # -- Editor ---------------------------------------------------------------
    ln_target = 4.5 if hc else 3.5
    ln_ratio = need("editor.line_number", "editor.background", ln_target)
    need("editor.active_line_number", "editor.background", 7.0)
    if contrast(st["editor.active_line_number"], st["editor.background"]) <= ln_ratio:
        err("editor.active_line_number must be stronger than editor.line_number")

    active_line = contrast(st["editor.active_line.background"], editor_bg)
    if active_line < (1.15 if hc else 1.08):
        err(f"editor.active_line.background too faint: {active_line:.2f}")

    def higher(first: str, second: str, bg: str, label: str, minimum: float, margin: float = 0.0) -> None:
        c1 = contrast(st[first], st[bg])
        c2 = contrast(st[second], st[bg])
        if c1 < minimum:
            err(f"{label}: {first} contrast {c1:.2f} < {minimum:.2f}")
        if c1 <= c2 + margin:
            err(f"{label}: {first} ({c1:.2f}) should be stronger than {second} ({c2:.2f})")

    higher("editor.active_wrap_guide", "editor.wrap_guide", "editor.background",
           "wrap guide", 1.25 if hc else 1.12)
    higher("editor.indent_guide_active", "editor.indent_guide", "editor.background",
           "indent guide", 1.6 if hc else 1.26)
    if contrast(st["editor.wrap_guide"], editor_bg) < (1.6 if hc else 1.15):
        err("editor.wrap_guide too faint")
    higher("panel.indent_guide_active", "panel.indent_guide", "panel.background",
           "panel indent guide", 1.5 if hc else 1.10)
    if contrast(st["panel.indent_guide"], st["panel.background"]) < (1.5 if hc else 1.12):
        err("panel.indent_guide too faint")
    if contrast(st["panel.indent_guide_hover"], st["panel.background"]) <= contrast(
        st["panel.indent_guide"], st["panel.background"]
    ):
        err("panel.indent_guide_hover should be stronger than panel.indent_guide")
    if contrast(st["editor.invisible"], editor_bg) < (2.0 if hc else 1.5):
        err("editor.invisible too faint")

    for key in (
        "editor.document_highlight.read_background",
        "editor.document_highlight.write_background",
        "editor.document_highlight.bracket_background",
        "editor.diff_hunk.added.background",
        "editor.diff_hunk.deleted.background",
        "editor.diff_hunk.added.hollow_background",
        "editor.diff_hunk.deleted.hollow_background",
        "editor.diff_hunk.added.hollow_border",
        "editor.diff_hunk.deleted.hollow_border",
    ):
        if not 0.05 <= alpha_of(st[key]) <= 0.8:
            err(f"{key}: unexpected alpha {alpha_of(st[key]):.2f}")
    if contrast(st["editor.diff_hunk.added.hollow_border"], editor_bg) <= contrast(
        st["editor.diff_hunk.added.background"], editor_bg
    ):
        err("diff hunk hollow border should be stronger than its fill")

    # -- Subtle surfaces ----------------------------------------------------------
    surface_sep = contrast(st["surface.background"], editor_bg)
    # Material Theme's ethos is one calm, flat tone. Panels should be
    # distinguishable from the editor, but only subtly.
    if hc:
        if not 1.12 <= surface_sep <= 1.30:
            err(f"surface vs editor separation should be ~1.16-1.25 in High Contrast: {surface_sep:.2f}")
    elif not 1.04 <= surface_sep <= 1.11:
        err(f"surface vs editor separation should be subtle (1.04-1.11): {surface_sep:.2f}")
    elevated_sep = contrast(st["elevated_surface.background"], st["surface.background"])
    if not 1.02 <= elevated_sep <= 1.25:
        err(f"elevated surface vs panel separation out of range: {elevated_sep:.2f}")
    bg_sep = contrast(st["background"], editor_bg)
    if not 1.05 <= bg_sep <= 1.30:
        err(f"app background vs editor separation out of range: {bg_sep:.2f}")

    # -- Borders and focus rings ------------------------------------------------
    # Borders are intentionally quiet in the regular themes (the original
    # Material Theme had no visible chrome borders at all); they just need to
    # be readable, with High Contrast giving them real definition.
    border_surface = contrast(st["border"], st["surface.background"])
    border_bg = contrast(st["border"], st["background"])
    if hc:
        if not 1.45 <= border_surface <= 2.15:
            err(f"HC border on surface out of range: {border_surface:.2f}")
        if not 1.45 <= border_bg <= 2.15:
            err(f"HC border on background out of range: {border_bg:.2f}")
        if contrast(st["border.variant"], st["surface.background"]) < 1.30:
            err("HC border.variant too faint on surface")
    else:
        if not 1.10 <= border_surface <= 1.28:
            err(f"border on surface should be barely-there (1.10-1.28): {border_surface:.2f}")
        if not 1.06 <= border_bg <= 1.25:
            err(f"border on background should be barely-there (1.06-1.25): {border_bg:.2f}")
        if not 1.06 <= contrast(st["border.variant"], st["surface.background"]) <= 1.22:
            err("border.variant on surface out of range")
    if st["border.focused"] != st["border.selected"]:
        err("border.focused and border.selected should match the accent")
    if not is_opaque(st["border.focused"]):
        err("border.focused must be opaque")
    for key in ("border.focused", "border.selected", "panel.focused_border", "pane.focused_border"):
        worst = min(contrast(st[key], bg) for bg in surfaces)
        if worst < 3.0:
            err(f"{key} is not a visible focus indicator: min contrast {worst:.2f} < 3.00")
    if alpha_of(st["border.transparent"]) != 0.0:
        err("border.transparent should be fully transparent")

    pane = st["pane_group.border"]
    pane_bg = contrast(pane, editor_bg)
    pane_surface = contrast(pane, st["surface.background"])
    if hc:
        if not 1.08 <= pane_bg <= 1.7:
            err(f"HC pane_group.border vs editor out of range: {pane_bg:.2f}")
        if not 1.28 <= pane_surface <= 1.45:
            err(f"HC pane_group.border vs panels out of range: {pane_surface:.2f}")
    else:
        if not 1.03 <= pane_bg <= 1.15:
            err(f"pane border should be barely-there (1.03-1.15): {pane_bg:.2f}")
        if not 1.03 <= pane_surface <= 1.15:
            err(f"pane border vs panels should be barely-there (1.03-1.15): {pane_surface:.2f}")

    # -- Tabs, title/status bar and surfaces -------------------------------------
    tab_sep = contrast(st["tab.active_background"], st["tab.inactive_background"])
    if hc:
        if not 1.12 <= tab_sep <= 1.30:
            err(f"HC tab separation out of range: {tab_sep:.2f}")
    elif not 1.045 <= tab_sep <= 1.115:
        err(f"active/inactive tab separation should be subtle (1.045-1.115): {tab_sep:.2f}")
    if not is_opaque(st["tab.active_background"]):
        err("tab.active_background must be opaque")
    if not is_opaque(st["elevated_surface.background"]):
        err("elevated_surface.background must be opaque")

    # -- Hover / active / selected states ----------------------------------------
    states = [
        ("element.hover", "element.background", 1.045, "element hover"),
        ("element.active", "element.hover", 1.02, "element active vs hover"),
        ("element.selected", "element.background", 1.10, "element selected"),
        ("ghost_element.hover", "ghost_element.background", 1.045, "ghost hover"),
        ("ghost_element.active", "ghost_element.hover", 1.02, "ghost active vs hover"),
        ("ghost_element.selected", "ghost_element.background", 1.08, "ghost selected"),
    ]
    for first, second, minimum, label in states:
        ratio = contrast(st[first], st[second])
        if ratio < minimum:
            err(f"{label} indistinguishable: {ratio:.2f} < {minimum:.2f}")
    if not (0.2 <= alpha_of(st["element.selection_background"]) <= 0.6):
        err("element.selection_background alpha should be 0.2..0.6")
    if not (0.2 <= alpha_of(st["drop_target.background"]) <= 0.8):
        err("drop_target.background alpha should be 0.2..0.8")

    # -- Scrollbars and minimap ---------------------------------------------------
    # Subtle by default (an opaque, high-contrast thumb would fight the calm
    # editor), but the idle thumb still has to be visible and hover/active must
    # clearly build on it.
    for prefix, (min_idle, max_idle) in (
        ("scrollbar.thumb", (1.55, 3.4)),
        ("minimap.thumb", (1.25, 2.4)),
    ):
        normal = st[f"{prefix}.background"]
        hover = st[f"{prefix}.hover_background"]
        active = st[f"{prefix}.active_background"]
        if not (alpha_of(normal) < alpha_of(hover) <= alpha_of(active)):
            err(f"{prefix}: hover/active must be more prominent than idle "
                f"({alpha_of(normal):.2f}, {alpha_of(hover):.2f}, {alpha_of(active):.2f})")
        idle_contrast = contrast(normal, st["surface.background"])
        if not min_idle <= idle_contrast <= max_idle:
            err(f"{prefix}.background contrast on panels ({idle_contrast:.2f}) out of {min_idle}..{max_idle}")
        if contrast(hover, st["surface.background"]) <= idle_contrast:
            err(f"{prefix}.hover_background should be more visible than idle")
    if alpha_of(st["scrollbar.track.background"]) > 0.2:
        err("scrollbar.track.background should be transparent or near-transparent")

    # -- Search -------------------------------------------------------------------
    match = st["search.match_background"]
    active_match = st["search.active_match_background"]
    if not 0.2 <= alpha_of(match) <= 0.7:
        err("search.match_background alpha should be 0.2..0.7")
    if alpha_of(active_match) <= alpha_of(match):
        err("search.active_match_background must be stronger than search.match_background")
    if alpha_of(active_match) > 0.85:
        err("search.active_match_background is nearly opaque")
    for label, overlay in (("match", match), ("active match", active_match)):
        comp = to_hex(composite(overlay, editor_bg))
        visibility = contrast(comp, editor_bg)
        if visibility < 1.45:
            err(f"search {label} highlight barely visible on the editor: {visibility:.2f} < 1.45")
        ratio = contrast(st["editor.foreground"], comp)
        if ratio < 3.0:
            err(f"editor.foreground unreadable on search {label} highlight: {ratio:.2f} < 3.00")

    # -- Syntax contrast -------------------------------------------------------------
    comment_target = 4.5 if hc else 3.0
    syntax_target = 5.5 if hc else 4.5
    syntax_ratios: list[float] = []
    comment_ratios: list[float] = []
    for capture, style in syntax.items():
        if not isinstance(style, dict):
            err(f"syntax.{capture}: not an object")
            continue
        unknown = set(style) - {"color", "background_color", "font_style", "font_weight"}
        if unknown:
            err(f"syntax.{capture}: unknown fields {sorted(unknown)}")
        color = style.get("color")
        if not isinstance(color, str) or not is_hex_color(color):
            err(f"syntax.{capture}: invalid color {color!r}")
            continue
        if not is_opaque(color):
            err(f"syntax.{capture}: color should be opaque")
        bgc = style.get("background_color")
        if bgc is not None and (not isinstance(bgc, str) or not is_hex_color(bgc)):
            err(f"syntax.{capture}: invalid background_color {bgc!r}")
        font_style = style.get("font_style")
        if font_style not in (None, "italic", "normal"):
            err(f"syntax.{capture}: invalid font_style {font_style!r}")
        weight = style.get("font_weight")
        if weight is not None and (not isinstance(weight, int) or isinstance(weight, bool)
                                   or weight not in range(100, 1000, 100)):
            err(f"syntax.{capture}: invalid font_weight {weight!r}")
        ratio = contrast(color, editor_bg)
        if capture in COMMENT_CAPTURES:
            comment_ratios.append(ratio)
            if ratio < comment_target:
                err(f"syntax.{capture} (comment): contrast {ratio:.2f} < {comment_target:.2f}")
        else:
            syntax_ratios.append(ratio)
            if ratio < syntax_target:
                err(f"syntax.{capture}: contrast {ratio:.2f} < {syntax_target:.2f}")

    # Semantic sanity: a handful of colours expected to differ from each other
    def syn(capture: str) -> str | None:
        entry = syntax.get(capture)
        return entry.get("color") if isinstance(entry, dict) else None

    if syn("keyword") in (syn("variable"), syn("string"), None):
        err("keyword must be coloured differently from variables and strings")
    if syn("type") in (syn("variable"), syn("function"), None):
        err("type must be coloured differently from variables and functions")
    if syn("function") in (syn("variable"), None):
        err("function must be coloured differently from variables")
    if syn("property") in (syn("variable"), syn("type"), None):
        err("property must be coloured differently from variables and types")
    if syn("operator") in (syn("variable"), None):
        err("operator must be coloured differently from variables")
    if syn("boolean") == syn("number"):
        err("boolean and number should use distinct colours")
    if syn("string.escape") == syn("string"):
        err("string.escape should differ from string")
    if syn("comment") != syn("comment.doc"):
        pass  # allowed, but they are expected to match in Material

    # -- Status colours ----------------------------------------------------------------
    status_target = 5.5 if hc else 4.5
    for base in STATUS_BASES:
        colour = st[base]
        for bg in surfaces:
            ratio = contrast(colour, bg)
            if ratio < status_target:
                err(f"status {base} on {bg}: contrast {ratio:.2f} < {status_target:.2f}")
        bg_alpha = alpha_of(st[f"{base}.background"])
        if not 0.05 <= bg_alpha <= 0.5:
            err(f"{base}.background alpha out of range: {bg_alpha:.2f}")
        if alpha_of(st[f"{base}.border"]) < 0.45:
            err(f"{base}.border too transparent")

    # -- Terminal ----------------------------------------------------------------------
    term_bg = st["terminal.background"]
    if not is_opaque(term_bg):
        err("terminal.background must be opaque")
    need("terminal.foreground", "terminal.background", 7.0)
    need("terminal.bright_foreground", "terminal.background", 7.0)
    need("terminal.dim_foreground", "terminal.background", muted_target)
    for ansi in TERMINAL_CHROMATIC:
        normal = st[f"terminal.ansi.{ansi}"]
        bright = st[f"terminal.ansi.bright_{ansi}"]
        dim = st[f"terminal.ansi.dim_{ansi}"]
        floor = 4.0 if hc else 3.0
        for label, colour in (("", normal), ("bright_", bright)):
            ratio = contrast(colour, term_bg)
            if ratio < floor:
                err(f"terminal.ansi.{label}{ansi} contrast {ratio:.2f} < {floor:.2f}")
        if bright == normal:
            err(f"terminal.ansi.bright_{ansi} is identical to terminal.ansi.{ansi}")
        if dim == normal:
            err(f"terminal.ansi.dim_{ansi} is identical to terminal.ansi.{ansi}")
    for ansi in ("white",):
        for label in ("", "bright_", "dim_"):
            key = f"terminal.ansi.{label}{ansi}"
            if contrast(st[key], term_bg) < (2.0 if label == "dim_" else 3.0):
                err(f"{key} is barely visible on terminal.background")

    # -- Version control ------------------------------------------------------------------
    for key in (
        "version_control.added", "version_control.deleted", "version_control.modified",
        "version_control.renamed", "version_control.conflict", "version_control.ignored",
    ):
        for bg in surfaces:
            ratio = contrast(st[key], bg)
            if ratio < status_target:
                err(f"{key} on {bg}: contrast {ratio:.2f} < {status_target:.2f}")
    for key, lo, hi in (
        ("version_control.word_added", 0.2, 0.7),
        ("version_control.word_deleted", 0.2, 0.7),
        ("version_control.conflict_marker.ours", 0.08, 0.5),
        ("version_control.conflict_marker.theirs", 0.08, 0.5),
    ):
        a = alpha_of(st[key])
        if not lo <= a <= hi:
            err(f"{key} alpha {a:.2f} outside {lo}..{hi}")

    # -- Vim colours ------------------------------------------------------------------------
    for mode in ("normal", "insert", "replace"):
        bg = st[f"vim.{mode}.background"]
        fg = st[f"vim.{mode}.foreground"]
        if alpha_of(bg) < 0.8:
            err(f"vim.{mode}.background should be an opaque cursor colour")
        ratio = contrast(fg, bg)
        if ratio < 4.5:
            err(f"vim.{mode} cursor text contrast {ratio:.2f} < 4.50")
        if contrast(bg, editor_bg) < 3.0:
            err(f"vim.{mode}.background not visible on the editor")
    if contrast(st["vim.helix_jump_label.foreground"], editor_bg) < 4.5:
        err("vim.helix_jump_label.foreground contrast < 4.50")
    for key in ("vim.visual.background", "vim.visual_line.background",
                "vim.visual_block.background", "vim.yank.background",
                "vim.helix_normal.background", "vim.helix_select.background"):
        if not 0.1 <= alpha_of(st[key]) <= 0.7:
            err(f"{key} alpha should be 0.1..0.7")

    stats[name] = {
        "hc": hc,
        "syntax_min": min(syntax_ratios) if syntax_ratios else 0.0,
        "comment": min(comment_ratios) if comment_ratios else 0.0,
        "muted": min(contrast(st["text.muted"], bg) for bg in surfaces),
        "line_number": ln_ratio,
        "border": contrast(st["border"], st["surface.background"]),
        "pane_border": pane_bg,
        "focus": min(contrast(st["border.focused"], bg) for bg in surfaces),
        "tab": tab_sep,
        "surface": surface_sep,
        "fg": contrast(st["editor.foreground"], editor_bg),
    }


def main() -> int:
    errors: list[str] = []
    raw = THEME_FILE.read_text()
    try:
        doc = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"invalid JSON: {exc}")
        return 1

    if doc.get("$schema") != "https://zed.dev/schema/themes/v0.2.0.json":
        errors.append(f"$schema should be v0.2.0, got {doc.get('$schema')!r}")
    for key in ("name", "author"):
        if not isinstance(doc.get(key), str) or not doc[key]:
            errors.append(f"top-level {key} missing")
    themes = doc.get("themes")
    if not isinstance(themes, list):
        print("themes must be a list")
        return 1

    stats: dict[str, dict] = {}
    seen_names: set[str] = set()
    for theme in themes:
        name = theme.get("name", "")
        if name in seen_names:
            errors.append(f"duplicate theme name {name!r}")
        seen_names.add(name)
        check_theme(theme, errors, stats)

    # Expected families: 6 base + 6 High Contrast
    if len(themes) != 12:
        errors.append(f"expected 12 themes, found {len(themes)}")
    dark = sum(1 for t in themes if t.get("appearance") == "dark")
    if dark != 10:
        errors.append(f"expected 10 dark themes, found {dark}")

    # High Contrast variants must be stronger than their base variant.
    for name, base in stats.items():
        if not base["hc"]:
            continue
        normal_name = name[: -len(" High Contrast")]
        normal = stats.get(normal_name)
        if normal is None:
            errors.append(f"High Contrast theme {name!r} has no base variant {normal_name!r}")
            continue
        for metric, label in (
            ("syntax_min", "syntax"),
            ("comment", "comments"),
            ("muted", "muted text"),
            ("line_number", "line numbers"),
            ("border", "borders"),
            ("pane_border", "pane borders"),
            ("surface", "surface separation"),
        ):
            if base[metric] <= normal[metric]:
                errors.append(
                    f"[{name}] HC {label} contrast ({base[metric]:.2f}) is not higher than "
                    f"{normal_name} ({normal[metric]:.2f})"
                )

    # Summary table
    header = f"{'theme':42s} {'fg':>5s} {'syn':>5s} {'cmt':>5s} {'mtd':>5s} {'line':>5s} {'bdr':>5s} {'pane':>5s} {'tab':>5s}"
    print(header)
    print("-" * len(header))
    for name, s in stats.items():
        print(
            f"{name:42s} {s['fg']:5.2f} {s['syntax_min']:5.2f} {s['comment']:5.2f} "
            f"{s['muted']:5.2f} {s['line_number']:5.2f} {s['border']:5.2f} "
            f"{s['pane_border']:5.2f} {s['tab']:5.2f}"
        )

    if errors:
        print(f"\nFAILED: {len(errors)} problem(s)")
        for message in errors:
            print(f"  - {message}")
        return 1
    print(f"\nOK: {len(themes)} themes, {len(COLOR_KEYS)} colour keys + syntax / accents / players")
    return 0


if __name__ == "__main__":
    sys.exit(main())
