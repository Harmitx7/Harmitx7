"""Two-column and narrow profile covers using the original portrait halftone."""

import base64
import os
import sys
from typing import Optional

import numpy as np
from PIL import Image, ImageEnhance

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.maiolica import finial, portrait_rim
from scripts.profile_style import label, svg

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

AVATAR_PATH = os.path.join(REPO_ROOT, "assets", "portrait_avatar.png")
OUTPUT_HERO_ASSETS = os.path.join(REPO_ROOT, "assets", "hero.svg")
OUTPUT_HERO_CARDS = os.path.join(REPO_ROOT, "cards", "hero.svg")
FONTS_DIR = os.path.join(REPO_ROOT, "fonts")

IS_STATIC = os.environ.get("STATIC") == "1"


def get_embedded_serif_b64() -> str:
    """Load and base64-encode Instrument Serif."""
    fpath = os.path.join(FONTS_DIR, "serif-400.woff")
    if os.path.exists(fpath):
        with open(fpath, "rb") as f:
            return base64.b64encode(f.read()).decode("ascii")
    return ""


def generate_halftone_matrix_paths(
    image_path: str,
    cols: int = 56,
    rows: int = 46,
    start_x: int = 488,
    start_y: int = 42,
    step_x: float = 6.2,
    step_y: float = 7.1,
    theme: str = "light",
) -> str:
    """
    Generate art-directed Swiss Exhibition Vector Halftone Matrix from portrait photo.
    Encodes 5 optical density tiers into single multi-point SVG subpaths (M{x} {y}h0)
    with stroke-linecap="round" for flawless, hardware-accelerated rendering under 50 KB.
    Both themes use the same dark ink on the yellow plate.
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Source portrait not found at: {image_path}")

    img = Image.open(image_path).convert("L")

    # Tight crop centering head and shoulders (460x460 -> 15..445, 8..448)
    cropped = img.crop((15, 8, 445, 448))

    # Enhance contrast to create crisp editorial tonal separation
    enhancer = ImageEnhance.Contrast(cropped)
    contrasted = enhancer.enhance(1.35)

    resized = contrasted.resize((cols, rows), Image.Resampling.LANCZOS)
    arr = np.array(resized)

    # 5 Calibrated optical density tiers (Deep Ink to Delicate Edge Feathering)
    tiers = {0: [], 1: [], 2: [], 3: [], 4: []}

    for r in range(rows):
        y = int(round(start_y + r * step_y))
        for c in range(cols):
            val = arr[r, c]
            if val >= 208:
                continue
            x = int(round(start_x + c * step_x))
            if val < 55:
                tiers[0].append((x, y))
            elif val < 95:
                tiers[1].append((x, y))
            elif val < 140:
                tiers[2].append((x, y))
            elif val < 180:
                tiers[3].append((x, y))
            else:
                tiers[4].append((x, y))

    # Density is encoded by dot area. Use the same plate in both themes.
    styles = [
        (step_x * factor, "var(--print)", f"dot-t{i}")
        for i, factor in enumerate((1.20, 1.0, 0.74, 0.48, 0.23))
    ]

    paths = []
    for t, pts in tiers.items():
        if not pts:
            continue
        sw, col, cls_name = styles[t]
        d_str = "".join([f"M{x} {y}h0" for x, y in pts])
        paths.append(
            f'<path class="{cls_name}" style="--i:{t}" d="{d_str}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" fill="none"/>'
        )

    return "\n    ".join(paths)


def render_hero_svg(
    source_portrait_path: Optional[str] = None, theme: str = "light", *, mobile=False
) -> str:
    """A cobalt cover with a circular two-ink print and an underlined portfolio URL."""
    matrix = generate_halftone_matrix_paths(
        source_portrait_path or AVATAR_PATH,
        cols=74,
        rows=74,
        start_x=0,
        start_y=0,
        step_x=1,
        step_y=1,
        theme=theme,
    )
    width, height = (390, 430) if mobile else (880, 492)
    pad = 20 if mobile else 36
    x, y, scale = (208, 20, 0.45) if mobile else (469, 30, 1.04)
    parts = [
        f"""<defs><clipPath id="plate"><circle cx="180" cy="180" r="151"/></clipPath></defs>
    <g transform="translate({x} {y}) scale({scale})">
    {portrait_rim()}
    <g id="halftone-matrix" clip-path="url(#plate)"><g transform="translate(29 29) scale({302/73:.5f})">{matrix}</g></g></g>"""
    ]
    # The fixed masks isolate each moving line without moving the link or biography.
    baselines = (96, 159) if mobile else (142, 251)
    upper = 0
    for i, (word, baseline) in enumerate(zip(("Harmit", "Kalal"), baselines)):
        lower = baseline + (6 if mobile else 8)
        line = label(
            pad - 3,
            baseline,
            word,
            71 if mobile else 136,
            "cream",
            "display name",
            attrs=f'style="--i:{i}"',
        )
        parts.append(
            f'<defs><clipPath id="line-{i}"><rect y="{upper}" width="{width}" '
            f'height="{lower-upper}"/></clipPath></defs>'
            f'<g clip-path="url(#line-{i})">{line}</g>'
        )
        upper = lower
    parts.append(
        label(
            pad,
            207 if mobile else 298,
            "Fullstack Engineer / Architect",
            17 if mobile else 21,
            "yellow",
            attrs='font-weight="bold"',
        )
    )
    lines = (
        [
            "AI Systems Engineer & Architect building",
            "anti-hallucination multi-agent governance",
            "and deterministic software systems.",
            "Specializing in autonomous runtimes,",
            "subagents & telemetry.",
        ]
        if mobile
        else [
            "AI Systems Engineer & Architect building",
            "anti-hallucination multi-agent governance and",
            "deterministic software systems. Specializing in",
            "autonomous runtimes, subagents & telemetry.",
        ]
    )
    for i, line in enumerate(lines):
        parts.append(
            label(
                pad,
                (237 if mobile else 330) + i * (22 if mobile else 24),
                line,
                17 if mobile else 18,
                "cream",
            )
        )
    parts.append(f'<path d="M{pad} {height-67}H{width-pad}" stroke="var(--cream)" opacity=".6"/>')
    parts.append(finial(width, height - 67))
    parts.append(
        label(
            pad,
            height - 36 if mobile else height - 26,
            "harmit.vercel.app",
            18 if mobile else 21,
            "cream",
            attrs='text-decoration="underline"',
        )
    )
    parts.append(
        label(
            pad if mobile else width - pad,
            height - 14 if mobile else height - 26,
            "Sys.arch // 19.0760° N, 72.8777° E",
            14 if mobile else 16,
            "cream",
            anchor="start" if mobile else "end",
        )
    )
    return svg(
        theme,
        width,
        height,
        "Harmit Kalal — Fullstack Engineer & Systems Architect",
        "".join(parts),
        scene="cover",
        paper="cover",
        fonts=("name",),
    )


def main():
    cards_dir = os.path.join(REPO_ROOT, "cards")
    assets_dir = os.path.join(REPO_ROOT, "assets")
    os.makedirs(cards_dir, exist_ok=True)
    os.makedirs(assets_dir, exist_ok=True)

    for theme in ["dark", "light"]:
        svg_content = render_hero_svg(AVATAR_PATH, theme=theme)
        card_path = os.path.join(cards_dir, f"hero-{theme}.svg")
        with open(card_path, "w", encoding="utf-8") as f:
            f.write(svg_content)
        size_kb = len(svg_content.encode("utf-8")) / 1024
        print(f"✔ Rendered {f'hero-{theme}.svg':<18} ({size_kb:4.1f} KB) -> {card_path}")

        # Also write default hero.svg as light copy for backward compatibility
        if theme == "light":
            default_path = os.path.join(cards_dir, "hero.svg")
            with open(default_path, "w", encoding="utf-8") as f:
                f.write(svg_content)
            asset_path = os.path.join(assets_dir, "hero.svg")
            with open(asset_path, "w", encoding="utf-8") as f:
                f.write(svg_content)


if __name__ == "__main__":
    main()
