"""Monthly GitHub activity and streaks from the cached contribution history."""

import json
import os
import sys
from typing import Any, Dict, Optional

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.profile_style import label, svg

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

DATA_CONTRIB = os.path.join(REPO_ROOT, "data", "contributions.json")
OUT_ASSET = os.path.join(REPO_ROOT, "assets", "monthly-activity.svg")
OUT_CARD = os.path.join(REPO_ROOT, "cards", "activity.svg")


def extract_monthly_data(contrib_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Extract and validate 12-month statistics from contributions JSON."""
    if contrib_data is None:
        if os.path.exists(DATA_CONTRIB):
            with open(DATA_CONTRIB, "r", encoding="utf-8") as f:
                contrib_data = json.load(f)
        else:
            contrib_data = {}

    total_contributions = contrib_data.get("total_contributions", 0)
    active_days = contrib_data.get("active_days", 0)
    total_calendar_days = contrib_data.get("total_calendar_days", 0)

    # Streak calculations
    longest_streak_obj = contrib_data.get("longest_streak") or {}
    longest_streak = (
        longest_streak_obj.get("days", 0) if isinstance(longest_streak_obj, dict) else 0
    )

    # Busiest day calculation
    busiest_day_obj = contrib_data.get("busiest_day") or {}
    busiest_day_commits = (
        busiest_day_obj.get("count", 0) if isinstance(busiest_day_obj, dict) else 0
    )

    # Monthly breakdown (exactly 12 months)
    monthly_raw = contrib_data.get("monthly_totals", [])
    if len(monthly_raw) >= 12:
        last12 = monthly_raw[-12:]
    else:
        # Fallback 12 months if sparse
        last12 = monthly_raw

    # Identify highest/peak month
    peak_count = 0
    peak_idx = -1
    for i, m in enumerate(last12):
        cnt = m.get("count", 0)
        if cnt > peak_count:
            peak_count = cnt
            peak_idx = i

    months = []
    for i, m in enumerate(last12):
        cnt = m.get("count", 0)
        is_peak = i == peak_idx
        is_current = i == len(last12) - 1
        months.append(
            {
                "key": m.get("key", ""),
                "label": m.get("label", ""),
                "year": m.get("year", 2026),
                "count": cnt,
                "is_peak": is_peak,
                "is_current": is_current,
            }
        )

    return {
        "total_contributions": total_contributions,
        "active_days": active_days,
        "total_calendar_days": total_calendar_days,
        "longest_streak": longest_streak,
        "current_streak": (contrib_data.get("current_streak") or {}).get("days"),
        "busiest_day_commits": busiest_day_commits,
        "months": months,
        "peak_count": peak_count,
        "peak_idx": peak_idx,
    }


# ══════════════════════════════════════════════════════════════════════════
# SVG RENDERING ENGINE
# ══════════════════════════════════════════════════════════════════════════
def render_monthly_activity_svg(
    stats: Optional[Dict[str, Any]] = None,
    theme: str = "light",
    is_static: Optional[bool] = None,
    *,
    mobile=False,
) -> str:
    """Bars share a zero baseline. The current and record streaks are independent."""
    if stats is None:
        stats = extract_monthly_data()
    width, height, pad = (390, 435, 20) if mobile else (880, 370, 36)
    total = stats["total_contributions"]
    headline = f"{total:,} contributions"
    parts = [
        label(pad, 53 if mobile else 70, headline, 43 if mobile else 64, "ink", "display"),
        label(
            pad if mobile else width - pad,
            80 if mobile else 65,
            "The last 12 months on GitHub",
            16 if mobile else 19,
            "muted",
            anchor="start" if mobile else "end",
        ),
    ]
    base = 207 if mobile else 218
    parts.append(f'<path d="M{pad} {base}H{width-pad}" stroke="var(--rule)"/>')
    pitch = (width - pad * 2) / 12
    bar = 17 if mobile else 24
    for i, m in enumerate(stats["months"]):
        x = round(pad + (i + 0.5) * pitch, 1)
        h = round(m["count"] / max(stats["peak_count"], 1) * (94 if mobile else 104), 2)
        color = "peak" if m["is_peak"] else "ink"
        if h:
            parts.append(
                f'<rect class="bar" style="--i:{i}" x="{x-bar/2}" y="{base-h}" width="{bar}" height="{h}" fill="var(--{color})"/>'
            )
        parts.append(
            label(x, base - h - 8, m["count"], 14 if mobile else 17, color, anchor="middle")
        )
        parts.append(
            label(x, base + 22, m["label"], 13 if mobile else 16, "muted", anchor="middle")
        )
    values = [
        (stats.get("current_streak"), "Current streak"),
        (stats["longest_streak"], "Longest streak"),
        (f'{stats["active_days"]} / {stats["total_calendar_days"]}', "Days with a contribution"),
        (stats["busiest_day_commits"], "On the busiest day"),
    ]
    columns = 2 if mobile else 4
    for i, (value, title) in enumerate(values):
        x = pad + (i % columns) * ((width - pad * 2 + 16) // columns)
        y = (254 if mobile else 264) + (i // columns) * 87
        if i < 2:
            value = (
                "Unavailable"
                if value is None
                else f"{value} day"
                if value == 1
                else f"{value} days"
            )
        parts.append(f'<path d="M{x} {y}h{167 if mobile else 190}" stroke="var(--rule)"/>')
        parts.append(label(x, y + 42, value, 36 if mobile else 42, "ink", "display"))
        parts.append(label(x, y + 66, title, 14 if mobile else 16, "muted"))
    return svg(
        theme,
        width,
        height,
        headline + " / The last 12 months on GitHub",
        "".join(parts),
        scene="activity",
        static=is_static,
    )


def compile_monthly_activity(
    contrib_path: str = DATA_CONTRIB,
) -> Dict[str, str]:
    """Compile and write monthly activity SVG in dark and light themes."""
    contrib_data = {}
    if os.path.exists(contrib_path):
        with open(contrib_path, "r", encoding="utf-8") as f:
            contrib_data = json.load(f)

    stats = extract_monthly_data(contrib_data)
    cards_dir = os.path.join(REPO_ROOT, "cards")
    assets_dir = os.path.join(REPO_ROOT, "assets")
    os.makedirs(cards_dir, exist_ok=True)
    os.makedirs(assets_dir, exist_ok=True)

    results = {}
    for theme in ["dark", "light"]:
        svg_content = render_monthly_activity_svg(stats, theme=theme)
        card_p = os.path.join(cards_dir, f"activity-{theme}.svg")
        with open(card_p, "w", encoding="utf-8") as f:
            f.write(svg_content)
        size_kb = len(svg_content.encode("utf-8")) / 1024
        print(f"✔ Compiled activity-{theme}.svg ({size_kb:.1f} KB) -> {card_p}")
        results[f"activity-{theme}.svg"] = card_p

        if theme == "light":
            default_p = os.path.join(cards_dir, "activity.svg")
            with open(default_p, "w", encoding="utf-8") as f:
                f.write(svg_content)
            asset_p = os.path.join(assets_dir, "monthly-activity.svg")
            with open(asset_p, "w", encoding="utf-8") as f:
                f.write(svg_content)

    return results


if __name__ == "__main__":
    compile_monthly_activity()
