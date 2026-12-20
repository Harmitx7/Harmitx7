"""Small, self-contained tile motifs. Reuse the painted strokes across the set."""

import re
from pathlib import Path

_TILE = (Path(__file__).resolve().parents[1] / "assets/maiolica.svg").read_text(encoding="utf-8")
_DEFS = _TILE[_TILE.index("<defs>") + 6 : _TILE.index("</defs>")]
_PAINT = re.sub(r">\s+<", "><", _DEFS).replace("xlink:href", "href")


def radial(motif: str, count: int) -> str:
    """Repeat a single painted sector without duplicating its path data."""
    return "".join(
        f'<use href="#{motif}" transform="rotate({360 * index / count:g})"/>'
        for index in range(count)
    )


def ceramic_edges(width: int, height: int) -> str:
    """Fit the separator tile inside the original side padding."""
    thickness = 11 if width == 390 else 18
    scale = thickness / 24
    strip = (
        f'<rect width="{height/scale:.3f}" height="24" fill="url(#tile)" '
        f'transform="rotate(90) scale({scale:.6f})"/>'
    )
    return (
        f'<defs>{_PAINT}</defs><g aria-hidden="true"><g transform="translate({thickness})">{strip}</g>'
        f'<g transform="translate({width})">{strip}</g></g>'
    )


def portrait_rim() -> str:
    """A twelve-flower border around the halftone portrait, in its 360-unit frame."""
    return f"""<defs>
      <g id="fleur">{radial("bloom", 4)}
        <circle r="2.6" fill="var(--gold)"/>
      </g>
      <g id="sector">
        <use href="#fleur" transform="translate(0 -166) rotate(45) scale(1.1)"/>
        <g transform="rotate(15) translate(0 -166)">
          <path fill="var(--cobalt)" d="M-33 5Q-23-15-7-5L0-10 7-5Q23-15 33 5Q19-6 13 2Q7 9 0 10Q-7 9-13 2Q-19-6-33 5"/>
          <path fill="var(--glaze)" d="M-29 1Q-18-11-7-3L0-7 7-3Q18-11 29 1Q17-7 10 2L0 7-10 2Q-17-7-29 1"/>
          <path fill="var(--ivory)" d="M-19-3Q-9-5 0 3Q9-5 19-3Q12-2 0 6Q-12-2-19-3"/>
          <path fill="var(--gold)" d="M0-5 4 0 0 5-4 0Z"/>
          <circle cx="-22" cy="5" r="2.2" fill="var(--cobalt)"/>
          <circle cx="22" cy="5" r="2.2" fill="var(--cobalt)"/>
        </g>
      </g>
    </defs>
    <g transform="translate(180 180)" aria-hidden="true">
      <circle r="179" fill="var(--ivory)" stroke="var(--gold)" stroke-width="2"/>
      <circle r="176.5" stroke="var(--cobalt)" fill="none"/>
      {radial("sector", 12)}
      <circle r="154" fill="var(--cobalt)" stroke="var(--gold)" stroke-width="2"/>
      <circle r="151" fill="var(--yellow)"/>
    </g>"""


def finial(width: int, y: int) -> str:
    """Close the cover's fine rule with two curling leaves and a gold lozenge."""
    return f"""<g transform="translate({width/2:g} {y})" aria-hidden="true">
      <rect x="-38" y="-6" width="76" height="12" fill="var(--cover)"/>
      <path fill="var(--gold)" d="M0-6 5 0 0 6-5 0Z"/>
      <g id="leaf">
        <path fill="var(--ivory)" d="M7 0Q15-10 22-4Q27 0 21 2Q17 2 18-2Q14-3 7 0M9 2Q13 6 17 3Q13 2 9 2"/>
        <path fill="var(--gold)" d="M22 5Q28-3 38 0Q32 1 22 5"/>
      </g>
      <use href="#leaf" transform="scale(-1 1)"/>
    </g>"""


def project_print(index: int, key: str, color: str, rail: int, height: int, mobile: bool) -> str:
    """Three related stencils, cropped to the ends of the numbered rail."""
    count = (8, 10, 12)[index]
    scale = "0.91" if mobile else "1.33 .54"
    crop = 4 if mobile else 2
    ink = "cream" if index == 0 else "rail-ink"
    return f"""<defs>
      <g id="blade">
        <path fill="currentColor" d="M0 0C-1-13-14-17-6-27Q-1-31 0-41Q1-31 6-27C14-17 1-13 0 0Z"/>
        <path fill="var(--rail)" d="M0-8C-1-16-7-19 0-29C7-19 1-16 0-8"/>
        <path fill="currentColor" d="M0-14Q-4-21 0-24Q4-21 0-14"/>
        <circle cy="-44" r="1.6" fill="currentColor"/>
      </g>
      <g id="rose">{radial("blade", count)}
        <circle r="9" fill="var(--rail)" stroke="currentColor" stroke-width="2"/>
        <circle r="5" fill="currentColor"/>
      </g>
    </defs>
    <g clip-path="url(#clip-{key})" aria-hidden="true"
       style="color:var(--{ink});--rail:var(--{color})">
      <use href="#rose" transform="translate({rail/2:g} -{crop}) scale({scale})" opacity=".75"/>
      <use href="#rose" transform="translate({rail/2:g} {height+crop}) scale({scale})" opacity=".75"/>
    </g>"""


def maker_mark(mobile: bool) -> str:
    """Reuse the painted border petals for a small tile on the colophon."""
    placement = "translate(343 31) scale(.61)" if mobile else "translate(440 54)"
    return f"""<g transform="{placement}" aria-hidden="true">
      <circle r="37" fill="var(--ivory)" stroke="var(--gold)" stroke-width="2"/>
      <circle r="34" fill="none" stroke="var(--cobalt)"/>
      <defs><g id="crown">
        <use href="#bloom" transform="translate(0 -12) scale(1.95)"/>
        <path fill="var(--glaze)" d="M5-11Q6-17 11-24Q10-15 5-11"/>
        <circle transform="rotate(22.5)" cy="-29" r="2" fill="var(--gold)"/>
      </g></defs>
      {radial("crown",8)}
      <circle r="11" fill="var(--cobalt)"/>
      <path fill="var(--gold)" d="M0-9Q1-1 9 0Q1 1 0 9Q-1 1-9 0Q-1-1 0-9"/>
    </g>"""
