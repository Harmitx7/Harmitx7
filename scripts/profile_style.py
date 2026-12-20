"""Shared type, colour and motion for the self-contained README images."""

import base64
import os
from html import escape
from pathlib import Path

from scripts.maiolica import ceramic_edges
from scripts.profile_motion import motion_css

ROOT = Path(__file__).resolve().parents[1]
STYLE = (ROOT / "design/profile.css").read_text(encoding="utf-8")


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
        name = {"name": "Instrument Serif", "serif": "Instrument Serif", "geist": "Geist"}[key]
        encoded = base64.b64encode((ROOT / f"fonts/{key}-400.woff").read_bytes()).decode()
        faces.append(
            f'@font-face{{font-family:"{name}";src:url(data:font/woff;base64,{encoded}) format("woff")}}'
        )
    edges = ceramic_edges(width, height) if paper == "cover" else ""
    # Leave design notes in the stylesheet source to stay inside the 50 KiB budget.
    style = STYLE[STYLE.index(":root") :] if edges else STYLE
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" class="{theme}" role="img">
<title>{escape(title)}</title>
<style>{style}{''.join(faces)}{motion_css(scene, static)}</style>
<rect width="100%" height="100%" fill="var(--{paper})"/>
{body}{edges}
</svg>"""
