"""One-shot motion for the profile. Each image has its own local load clock.

Only include rules a given scene uses: each self-contained SVG has a 50 KiB limit.
The SVG markup is always the final pose. A static export needs no animation CSS.
"""

TOKENS = """
:root {
  --enter: cubic-bezier(.05,.7,.1,1);
  --standard: cubic-bezier(.2,0,0,1);
  --utility: cubic-bezier(0,0,0,1);
  --beat: 40ms;
  --ink-time: 200ms;
  --week-time: 250ms;
  --move-time: 350ms;
  --headline-time: 500ms;
  --portrait-start: 100ms;
  --project-start: 550ms;
  --calendar-start: 1000ms;
  --bar-start: 1750ms;
}
"""

SCENES = {
    "cover": """
    @keyframes typeset { from { transform: translateY(.42em); opacity: .45 } }
    @keyframes register { from { transform: translateY(1px); opacity: .24 } }
    .name { animation: typeset var(--headline-time) var(--enter) calc(var(--i) * var(--beat)) backwards }
    #halftone-matrix path {
      animation: register var(--ink-time) var(--standard)
        calc(var(--portrait-start) + var(--i) * var(--beat)) backwards;
    }
    """,
    "project": """
    :root {
      --sweep-time: 900ms;
      --sweep-curve: cubic-bezier(.32,0,.28,1);
      --glint: .17;
      --tint: .105;
    }
    :root.dark { --glint: .16; --tint: .13 }
    @keyframes index-entry { from { transform: translateX(-14px); opacity: .72 } }
    @keyframes shimmer {
      from { transform: translateX(var(--start)) }
      to { transform: translateX(var(--end)) }
    }
    .sheen {
      transform: translateX(var(--end));
      opacity: 1;
      animation: shimmer var(--sweep-time) var(--sweep-curve)
        calc(var(--project-start) + var(--move-time) + var(--i) * var(--beat)) backwards;
    }
    .entry {
      animation: index-entry var(--move-time) var(--enter)
        calc(var(--project-start) + var(--i) * var(--beat)) backwards;
    }
    """,
    "calendar": """
    @keyframes deposit { from { opacity: .22 } }
    .weeks {
      animation: deposit var(--week-time) var(--utility)
        calc(var(--calendar-start) + var(--i) * var(--beat)) backwards;
    }
    """,
    "activity": """
    @keyframes measure { from { transform: scaleY(0) } }
    .bar {
      transform-box: fill-box;
      transform-origin: center bottom;
      animation: measure var(--move-time) var(--standard)
        calc(var(--bar-start) + var(--i) * var(--beat)) backwards;
    }
    """,
}


def motion_css(scene: str | None, static: bool) -> str:
    """Opt into movement only with a positive match. No timers or retained fill layers."""
    if static or scene is None:
        return ""
    return (
        TOKENS
        + "@media (prefers-reduced-motion: no-preference) {"
        + SCENES[scene]
        + "}\n@media (prefers-reduced-motion: reduce) { * { animation: none } }"
    )
