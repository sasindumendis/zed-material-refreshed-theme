"""Small color helpers shared by the generator and the validator.

Colors are represented as ``#RRGGBB`` / ``#RRGGBBAA`` strings (the format Zed
uses). All contrast math follows WCAG 2.x relative luminance.
"""

from __future__ import annotations

from typing import Iterable, Sequence, Tuple

RGBA = Tuple[float, float, float, float]

_HEX_DIGITS = set("0123456789abcdefABCDEF")


def is_hex_color(value: str) -> bool:
    if not isinstance(value, str) or not value.startswith("#"):
        return False
    body = value[1:]
    return len(body) in (6, 8) and all(ch in _HEX_DIGITS for ch in body)


def parse(color: str) -> RGBA:
    """Parse ``#RRGGBB`` or ``#RRGGBBAA`` into floats in [0, 1]."""
    if not is_hex_color(color):
        raise ValueError(f"not a hex color: {color!r}")
    body = color[1:]
    if len(body) == 6:
        body += "FF"
    return tuple(int(body[i : i + 2], 16) / 255.0 for i in (0, 2, 4, 6))  # type: ignore[return-value]


def to_hex(rgba: Sequence[float]) -> str:
    """Format float RGBA as ``#RRGGBB`` (opaque) or ``#RRGGBBAA``."""
    r, g, b, a = rgba
    body = "".join(f"{max(0, min(255, round(c * 255))):02X}" for c in (r, g, b))
    if a >= 0.9995:
        return f"#{body}"
    return f"#{body}{max(0, min(255, round(a * 255))):02X}"


def alpha(color: str, opacity: float) -> str:
    """Return ``color`` with its alpha channel replaced by ``opacity`` (0..1)."""
    r, g, b, _ = parse(color)
    return to_hex((r, g, b, opacity))


def mix(a: str, b: str, t: float) -> str:
    """Blend ``a`` towards ``b`` by ``t`` (0..1) in sRGB space."""
    ca, cb = parse(a), parse(b)
    return to_hex(tuple(ca[i] * (1 - t) + cb[i] * t for i in range(4)))


def composite(fg: str, bg: str) -> RGBA:
    """Alpha-composite ``fg`` over an opaque ``bg`` and return opaque RGB."""
    f, b = parse(fg), parse(bg)
    a = f[3]
    return (
        f[0] * a + b[0] * (1 - a),
        f[1] * a + b[1] * (1 - a),
        f[2] * a + b[2] * (1 - a),
        1.0,
    )


def luminance(rgb: Sequence[float]) -> float:
    channels = []
    for c in rgb[:3]:
        channels.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast(fg: str, bg: str) -> float:
    """WCAG contrast ratio between ``fg`` (may be translucent) and opaque ``bg``."""
    l1 = luminance(composite(fg, bg))
    l2 = luminance(parse(bg))
    if l1 < l2:
        l1, l2 = l2, l1
    return (l1 + 0.05) / (l2 + 0.05)


def best_contrast(fg: str, bgs: Iterable[str]) -> float:
    """Lowest contrast ratio of ``fg`` across all ``bgs``."""
    return min(contrast(fg, bg) for bg in bgs)


def blend_to_contrast(
    start: str, toward: str, bgs: Sequence[str], target: float
) -> str:
    """Blend ``start`` towards ``toward`` until it reaches ``target`` contrast.

    The blend is with opaque ``bgs``; the returned color keeps ``start``'s hue
    as much as possible. If ``start`` already passes it is returned unchanged
    (normalised to upper-case hex).
    """
    if best_contrast(start, bgs) >= target:
        return to_hex(parse(start))
    if best_contrast(toward, bgs) < target:
        raise ValueError(
            f"cannot reach contrast {target} from {start} towards {toward} on {bgs}"
        )
    lo, hi = 0.0, 1.0
    for _ in range(32):
        mid = (lo + hi) / 2
        if best_contrast(mix(start, toward, mid), bgs) >= target:
            hi = mid
        else:
            lo = mid
    return mix(start, toward, hi)
