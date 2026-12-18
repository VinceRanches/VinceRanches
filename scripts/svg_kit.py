"""Small SVG helpers: text drawn as outlines, chips and the card frame.

GitHub shows README images without loading fonts, so every word is drawn as an outline.
That way the cards look the same on every computer and phone.
"""

import re
from dataclasses import dataclass
from functools import lru_cache
from html import escape
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen

FONT_DIR = Path(__file__).parent / "fonts"
UNITS_PER_EM = 1000

INK = "#f3f5ff"
MUTED = "#aab2d8"
ACCENT = "#9aa3ff"
BORDER = "#2f3878"
CHIP_FILL = "#151b3a"
CHIP_BORDER = "#36407f"

CHIP_HEIGHT = 32
CHIP_PADDING = 12
CHIP_GAP = 8
CHIP_TEXT_SIZE = 14


@dataclass(frozen=True)
class Face:
    """One font file at one weight."""

    key: str
    file_name: str
    weight: int


BOLD = Face(
    key="b",
    file_name="SpaceGrotesk.ttf",
    weight=700,
)
REGULAR = Face(
    key="r",
    file_name="SpaceGrotesk.ttf",
    weight=400,
)
MONO = Face(
    key="m",
    file_name="JetBrainsMono.ttf",
    weight=500,
)
FACES = {face.key: face for face in (BOLD, REGULAR, MONO)}


@lru_cache
def load_font(face: Face) -> hb.Font:
    data = (FONT_DIR / face.file_name).read_bytes()
    font = hb.Font(hb.Face(data))
    font.scale = (UNITS_PER_EM, UNITS_PER_EM)
    font.set_variations({"wght": face.weight})
    return font


def shape(content: str, face: Face) -> list[tuple[int, int]]:
    """Return (glyph id, advance) pairs, kerning included."""
    buffer = hb.Buffer()
    buffer.add_str(content)
    buffer.guess_segment_properties()
    hb.shape(
        load_font(face=face),
        buffer,
        {"liga": False, "calt": False},
    )
    glyphs = [
        (info.codepoint, position.x_advance)
        for info, position in zip(
            buffer.glyph_infos,
            buffer.glyph_positions,
            strict=True,
        )
    ]
    if any(glyph_id == 0 for glyph_id, _ in glyphs):
        raise ValueError(f"{face.file_name} has no glyph for a character in {content!r}")
    return glyphs


def text_width(
    content: str,
    face: Face,
    size: float,
) -> float:
    return sum(advance for _, advance in shape(content=content, face=face)) * size / UNITS_PER_EM


def text(
    content: str,
    x: float,
    y: float,
    size: float,
    face: Face = REGULAR,
    fill: str = INK,
    anchor: str = "start",
) -> str:
    """Draw one line of text; y is the baseline."""
    width = text_width(
        content=content,
        face=face,
        size=size,
    )
    left = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
    scale = size / UNITS_PER_EM
    uses = []
    pen_x = 0
    for glyph_id, advance in shape(content=content, face=face):
        uses.append(f'<use href="#{face.key}{glyph_id}" x="{pen_x}"/>')
        pen_x += advance
    return (
        f'<g data-text="{escape(content)}" fill="{fill}" '
        f'transform="translate({left:.1f} {y:.1f}) scale({scale:.4f} {-scale:.4f})">'
        f'{"".join(uses)}</g>'
    )


def wrap(
    content: str,
    face: Face,
    size: float,
    max_width: float,
) -> list[str]:
    lines = [""]
    for word in content.split():
        candidate = f"{lines[-1]} {word}".strip()
        if (
            text_width(
                content=candidate,
                face=face,
                size=size,
            )
            <= max_width
        ):
            lines = [*lines[:-1], candidate]
        else:
            lines = [*lines, word]
    return lines


def paragraph(
    content: str,
    x: float,
    y: float,
    size: float,
    max_width: float,
    fill: str = MUTED,
) -> tuple[str, float]:
    """Draw wrapped text; return it with the baseline of its last line."""
    line_height = size * 1.45
    lines = wrap(
        content=content,
        face=REGULAR,
        size=size,
        max_width=max_width,
    )
    drawn = [
        text(
            content=line,
            x=x,
            y=y + index * line_height,
            size=size,
            fill=fill,
        )
        for index, line in enumerate(lines)
    ]
    return "".join(drawn), y + (len(lines) - 1) * line_height


def chips(
    labels: tuple[str, ...],
    x: float,
    y: float,
    max_width: float,
) -> tuple[str, float]:
    """Draw a wrapping row of chips from the top left; return it with its bottom edge."""
    drawn = []
    left, top = x, y
    for label in labels:
        width = (
            text_width(
                content=label,
                face=MONO,
                size=CHIP_TEXT_SIZE,
            )
            + 2 * CHIP_PADDING
        )
        if left > x and left + width > x + max_width:
            left, top = x, top + CHIP_HEIGHT + CHIP_GAP
        drawn.append(
            f'<rect x="{left:.1f}" y="{top:.1f}" width="{width:.1f}" height="{CHIP_HEIGHT}" '
            f'rx="{CHIP_HEIGHT / 2}" fill="{CHIP_FILL}" stroke="{CHIP_BORDER}"/>'
        )
        drawn.append(
            text(
                content=label,
                x=left + CHIP_PADDING,
                y=top + 21,
                size=CHIP_TEXT_SIZE,
                face=MONO,
            )
        )
        left += width + CHIP_GAP
    return "".join(drawn), top + CHIP_HEIGHT


def glyph_outlines(body: str) -> str:
    """Define each glyph the drawing uses, once."""
    outlines = []
    for key, glyph_id in sorted(set(re.findall(r'href="#([brm])(\d+)"', body))):
        pen = SVGPathPen(None, ntos=lambda value: str(round(value)))
        load_font(face=FACES[key]).draw_glyph_with_pen(int(glyph_id), pen)
        outlines.append(f'<path id="{key}{glyph_id}" d="{pen.getCommands()}"/>')
    return "".join(outlines)


def card(
    title: str,
    width: int,
    height: float,
    body: str,
    style: str = "",
    radius: int = 18,
) -> str:
    """Wrap a drawing in the shared night-sky card."""
    frame = f'x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5:.1f}" rx="{radius}"'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height:.0f}" '
        f'viewBox="0 0 {width} {height:.0f}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title><style>{style}</style><defs>"
        '<linearGradient id="sky" x1="0" y1="0" x2="1" y2="1">'
        '<stop stop-color="#0d1330"/><stop offset="1" stop-color="#060916"/></linearGradient>'
        '<radialGradient id="glow-a"><stop stop-color="#4b5bff" stop-opacity=".30"/>'
        '<stop offset="1" stop-color="#4b5bff" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="glow-b"><stop stop-color="#a146ff" stop-opacity=".24"/>'
        '<stop offset="1" stop-color="#a146ff" stop-opacity="0"/></radialGradient>'
        f'<clipPath id="frame"><rect {frame}/></clipPath>{glyph_outlines(body=body)}</defs>'
        f'<g clip-path="url(#frame)"><rect width="{width}" height="{height:.0f}" fill="url(#sky)"/>'
        f'<ellipse cx="{width * 0.12:.0f}" cy="0" rx="{width * 0.4:.0f}" ry="{height * 0.6:.0f}" '
        'fill="url(#glow-a)"/>'
        f'<ellipse cx="{width * 0.85:.0f}" cy="{height:.0f}" rx="{width * 0.42:.0f}" '
        f'ry="{height * 0.7:.0f}" fill="url(#glow-b)"/>{body}</g>'
        f'<rect {frame} fill="none" stroke="{BORDER}" stroke-width="1.5"/></svg>\n'
    )
