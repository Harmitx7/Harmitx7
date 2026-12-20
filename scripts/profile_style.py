"""Shared type, colour and motion for the self-contained README images."""

import base64
import os
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STYLE = (ROOT / "design/profile.css").read_text(encoding="utf-8")
MOTION = """
@keyframes imprint { from { opacity: .64; transform: translateY(3px) } }
@media (prefers-reduced-motion: no-preference) {
  .imprint { animation: imprint 420ms cubic-bezier(.16,1,.3,1) }
}
@media (prefers-reduced-motion: reduce) { .imprint { animation: none } }
"""


def label(x, y, value, size=16, color="ink", face="", anchor="start", attrs=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="var(--{color})" '
        f'class="{face}" text-anchor="{anchor}" {attrs}>{escape(str(value))}</text>'
    )


def svg(theme, width, height, title, body, *, paper="paper", static=None, fonts=("serif", "geist")):
    if static is None:
        static = os.getenv("STATIC") == "1"
    faces = []
    for key in fonts:
        name = {"serif": "Instrument Serif", "geist": "Geist"}[key]
        encoded = base64.b64encode((ROOT / f"fonts/{key}-400.woff").read_bytes()).decode()
        faces.append(
            f'@font-face{{font-family:"{name}";src:url(data:font/woff;base64,{encoded}) format("woff")}}'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" class="{theme}" role="img">
<title>{escape(title)}</title>
<style>{STYLE}{''.join(faces)}{'' if static else MOTION}</style>
<rect width="100%" height="100%" fill="var(--{paper})"/>
{body}
</svg>"""
