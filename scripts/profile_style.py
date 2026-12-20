"""Shared type, colour and motion for the self-contained README images."""

import base64
import os
import re
from html import escape
from pathlib import Path

from scripts.profile_motion import motion_css

ROOT = Path(__file__).resolve().parents[1]
STYLE = (ROOT / "design/profile.css").read_text(encoding="utf-8")


def ceramic_edges(width: int, height: int) -> str:
    """Fit the same majolica repeat inside the cover's existing side padding."""
    art = (ROOT / "assets/maiolica.svg").read_text(encoding="utf-8")
    defs = art[art.index("<defs>") : art.index("</defs>") + 7]
    # Each card is a standalone image. Inline only the local paint definitions.
    defs = re.sub(r">\s+<", "><", defs).replace("xlink:href", "href")
    thickness = 11 if width == 390 else 18
    scale = thickness / 24
    strip = (
        f'<rect width="{height/scale:.3f}" height="24" fill="url(#tile)" '
        f'transform="rotate(90) scale({scale:.6f})"/>'
    )
    return (
        f'{defs}<g aria-hidden="true"><g transform="translate({thickness})">{strip}</g>'
        f'<g transform="translate({width})">{strip}</g></g>'
    )


def label(x, y, value, size=16, color="ink", face="", anchor="start", attrs=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="var(--{color})" '
        f'class="{face}" text-anchor="{anchor}" {attrs}>{escape(str(value))}</text>'
    )


def svg(
    theme,
    width,
    height,
    title,
    body,
    *,
    scene=None,
    paper="paper",
    static=None,
    fonts=("serif", "geist"),
):
    if static is None:
        static = os.getenv("STATIC") == "1"
    faces = []
    for key in fonts:
        name = {"serif": "Instrument Serif", "geist": "Geist"}[key]
        encoded = base64.b64encode((ROOT / f"fonts/{key}-400.woff").read_bytes()).decode()
        faces.append(
            f'@font-face{{font-family:"{name}";src:url(data:font/woff;base64,{encoded}) format("woff")}}'
        )
    edges = ceramic_edges(width, height) if paper == "cover" else ""
    # Leave design notes in the stylesheet source to stay inside the 50 KiB budget.
    style = STYLE[STYLE.index(":root"):] if edges else STYLE
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" class="{theme}" role="img">
<title>{escape(title)}</title>
<style>{style}{''.join(faces)}{motion_css(scene, static)}</style>
<rect width="100%" height="100%" fill="var(--{paper})"/>
{body}{edges}
</svg>"""
