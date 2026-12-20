"""
Harmit Kalal (@Harmitx7) — "Every day, in blue" Premium GitHub Contribution Calendar Generator
Visual Direction: High-contrast Swiss/Editorial typography, warm paper-and-ink canvas (#F3F3F0),
53-week chronological contribution grid with five-tier blue intensity progression.
Strictly Camo-compliant (< 50 KB), self-contained, and valid SVG XML.
"""

import json
import os
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.profile_style import label, svg

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

DATA_CONTRIB = os.path.join(REPO_ROOT, "data", "contributions.json")
OUT_ASSET = os.path.join(REPO_ROOT, "assets", "contribution-calendar.svg")
OUT_CARD = os.path.join(REPO_ROOT, "cards", "heatmap.svg")


def extract_calendar_data(contrib_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Extract and validate 53-week contribution grid from contributions JSON."""
    if contrib_data is None:
        if os.path.exists(DATA_CONTRIB):
            with open(DATA_CONTRIB, "r", encoding="utf-8") as f:
                contrib_data = json.load(f)
        else:
            contrib_data = {}

    raw_weeks = contrib_data.get("weeks", [])
    total_contributions = contrib_data.get("total_contributions", 0)

    # Ensure 53 weeks
    if len(raw_weeks) > 53:
        weeks = raw_weeks[-53:]
    else:
        weeks = raw_weeks

    # Calculate month label positions (first week each month occurs)
    month_positions: List[Tuple[int, str]] = []
    seen_months = set()

    for col_idx, week in enumerate(weeks):
        for day in week:
            if not day:
                continue
            d_str = day.get("date")
            if not d_str:
                continue
            try:
                dt = datetime.strptime(d_str, "%Y-%m-%d")
                m_key = dt.strftime("%Y-%m")
                if m_key not in seen_months:
                    seen_months.add(m_key)
                    month_positions.append((col_idx, dt.strftime("%b")))
            except Exception:
                pass

    return {
        "weeks": weeks,
        "total_contributions": total_contributions,
        "month_positions": month_positions,
    }


# ══════════════════════════════════════════════════════════════════════════
# SVG RENDERING ENGINE
# ══════════════════════════════════════════════════════════════════════════
def render_contribution_calendar_svg(
    calendar_data: Optional[Dict[str, Any]] = None,
    theme: str = "light",
    is_static: Optional[bool] = None,
    *,
    mobile=False,
) -> str:
    """Each day is one dot. Missing days leave blank space at either end."""
    data = extract_calendar_data() if calendar_data is None else calendar_data
    width, height, pad = (390, 202, 20) if mobile else (880, 250, 36)
    step = (width - pad * 2) / 53
    top = 89 if mobile else 90
    parts = [
        label(
            pad, 46 if mobile else 57, "Every day, in blue", 36 if mobile else 50, "ink", "display"
        ),
        label(
            pad if mobile else width - pad,
            70 if mobile else 53,
            "Refreshed daily",
            15 if mobile else 17,
            "muted",
            anchor="start" if mobile else "end",
        ),
    ]
    paths = [[] for _ in range(5)]
    for col, week in enumerate(data["weeks"]):
        for row, day in enumerate(week):
            if day is None:
                continue
            level = day.get("level", 0)
            paths[level if level in range(5) else 0].append(f"M{col} {row}h0")
    parts.append(
        f'<g class="imprint"><g transform="translate({pad+step/2:.2f} {top}) scale({step:.5f})" stroke-linecap="round">'
    )
    for level, path in enumerate(paths):
        parts.append(
            f'<path d="{"".join(path)}" stroke="var(--level{level})" stroke-width="{.59 if not level else .85}"/>'
        )
    parts.append("</g></g>")
    # Label from right to left so a short first month never crowds the next.
    limit = width - pad + 1
    for col, month in reversed(data["month_positions"]):
        x = min(pad + col * step, width - pad - 30)
        if x + 30 <= limit:
            parts.append(
                label(round(x), 155 if mobile else 221, month, 13 if mobile else 15, "muted")
            )
            limit = x - 8
    x, y = (width - 168, 181) if mobile else (width - 365, 47)
    parts.append(label(x, y + 5, "less", 14 if mobile else 16, "muted"))
    for i in range(5):
        parts.append(f'<circle cx="{x+36+14*i}" cy="{y}" r="5" fill="var(--level{i})"/>')
    parts.append(label(x + 105, y + 5, "more", 14 if mobile else 16, "muted"))
    return svg(
        theme,
        width,
        height,
        "Every day, in blue / 53 weeks / REFRESHED DAILY",
        "".join(parts),
        static=is_static,
    )


def compile_contribution_calendar(
    contrib_path: str = DATA_CONTRIB,
) -> Dict[str, str]:
    """Compile and write contribution calendar SVG in dark and light themes."""
    contrib_data = {}
    if os.path.exists(contrib_path):
        with open(contrib_path, "r", encoding="utf-8") as f:
            contrib_data = json.load(f)

    cal_data = extract_calendar_data(contrib_data)
    cards_dir = os.path.join(REPO_ROOT, "cards")
    assets_dir = os.path.join(REPO_ROOT, "assets")
    os.makedirs(cards_dir, exist_ok=True)
    os.makedirs(assets_dir, exist_ok=True)

    results = {}
    for theme in ["dark", "light"]:
        svg_content = render_contribution_calendar_svg(cal_data, theme=theme)
        card_p = os.path.join(cards_dir, f"heatmap-{theme}.svg")
        with open(card_p, "w", encoding="utf-8") as f:
            f.write(svg_content)
        size_kb = len(svg_content.encode("utf-8")) / 1024
        print(f"✔ Compiled heatmap-{theme}.svg ({size_kb:.1f} KB) -> {card_p}")
        results[f"heatmap-{theme}.svg"] = card_p

        if theme == "light":
            # Default backward compatibility
            default_p = os.path.join(cards_dir, "heatmap.svg")
            with open(default_p, "w", encoding="utf-8") as f:
                f.write(svg_content)
            asset_p = os.path.join(assets_dir, "contribution-calendar.svg")
            with open(asset_p, "w", encoding="utf-8") as f:
                f.write(svg_content)

    return results


if __name__ == "__main__":
    compile_contribution_calendar()
