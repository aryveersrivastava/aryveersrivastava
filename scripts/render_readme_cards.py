import base64
import json
import os
from html import escape
from pathlib import Path

STATIC = os.getenv("STATIC", "0") == "1"
CARDS_DIR = Path("cards")
FONTS_DIR = Path("fonts")

# --- COLOR PALETTE (Dark Obsidian + Silver-White Portrait + Cyan / Teal / Gold) ---
BG = "#0B1120"
PANEL = "#071A3D"
BORDER = "#1E293B"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
SILVER = "#E2E8F0"
CYAN = "#00E5FF"
TEAL = "#00D4AA"
GOLD = "#F59E0B"
LEVEL_COLORS = ["#111C33", "#0E4D64", "#088395", "#00B8D9", "#00E5FF"]

# --- 44-ROW SILVER-WHITE ASCII PORTRAIT ---
PORTRAIT_LINES = [
    "                                ...",
    "                            ::,,.,.,,,,",
    "                         ,.:,,:,,,:::,,..,.",
    "                       :,,;:::,,::,;:,,....,,",
    "                      ,.::,:,.....,:,,......,,,.",
    "                      ;:;:,......,,.....:;;::,,,,",
    "                     :::::,,,....,:,.,:.,:;:,,,,,.",
    "                  ;,,:::,:::,:::,:+:,,,:.::,,,,.,:,",
    "                  =,,:,,,:;+=*#*##+++:,;,,,,.....,,",
    "                  :,,,,,:*#%%%@@@@****+;,,,,......,,",
    "                  .,,.,:*#%%@@@@@@*#*#*+;,,.......,,",
    "                 ,,,..,*#%%@@@@@@@*##**+=;,.......,,.",
    "                 :,,..:*#%%@@@@@@@%*##*+*+:,........,",
    "                  :...+*#%@@@@@@@@%**#*+*==:.......,,",
    "                  ,...=*==**#%%#**+;;;;;+==+,........",
    "                  ,,.,,::,:;+*#=;;:,,;++::+=+,.....,",
    "                   :,;=+::;;+#@#=;;;;:+;;+;++:....,",
    "                     ;;;+*#*#%%##**#***+;;=++;,..,",
    "                     *==*###%@%###%%%%####**=+,,.,",
    "                     ##%%%%#@@%%##%@@@@@%%#*==,,++",
    "                     %%%@@#+**++#=@@@@@@@%#*==:=+;+",
    "                     #%%%@#+=+==+=%@@@@@%##*=+:;=#*",
    "                     ##%%%*+*#*=*%%%%%%%###==;;=+*#",
    "                     ####==*###***=*%%%%##*=+;;=**=",
    "                     ***;+;+=+=++++++####*=+;:+=**",
    "                     +===+*#%%%#**===*#*==++;:+##",
    "                      +=**+;::;;+**#***==+=;;;",
    "                      ++==***####****====+;;:+",
    "                       ++***###%%###====+:::;",
    "                        :+++=++++==++;;;:,:;+",
    "                         ,::,,,,,:,,,,,,,:;++",
    "                         +,,..,,......,,:;+++",
    "                         =+:,,....,,:::;;++++",
    "                        *==+;:,,:::;;;;++++++",
    "                        ***=+;;;;+++;++++==++",
    "                      +=****=+++;;++++++====++,.",
    "                  ,,,+*=*****===+++++++=====++++,",
    "               ,,,,,,*#=****#*==***=========++===,,,",
    "            ,,,,,,,,,*#*****#**=====++=========*=,,,,,,",
    "        ,,,,,,,,,,,,,=%*###****==++++=========**;,,,,,,,,,",
    "     :,,,,,,,,,,,,,,,;%####**#**=========*****#=,,,,,,,,,,,,,",
    " ,,,,,,,,,,,,,,,,,,,,,*%%%%%###**====**=*#####*,,,,,,,,,,,,,,,::",
    " ,,,,,,,,,,,,,,,,,,,,,,#%%%%%%%%########%%%%#*,,,,,,,,,,,,,,,,,,",
    " ,,,,,,,,,,,,,,,,,,,,,,:#%@%%@%%%%%%%%%%%%%%+,,,,,,,,,,,,,,,,,,,",
]


def load_font_css() -> str:
    """Automatically embeds optional subsetted .woff fonts placed inside fonts/."""
    rules = []
    font_map = {
        "DisplayFont": FONTS_DIR / "display.woff",
        "MonoFont": FONTS_DIR / "mono.woff",
    }
    for family, path in font_map.items():
        if path.exists():
            b64 = base64.b64encode(path.read_bytes()).decode()
            rules.append(
                f"@font-face{{font-family:'{family}';src:url(data:font/woff;base64,{b64}) format('woff');}}"
            )
    return "\n".join(rules)


FONT_CSS = load_font_css()
DISPLAY_STACK = "'DisplayFont', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif"
MONO_STACK = "'MonoFont', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Courier New', monospace"


def load_data() -> dict:
    p = Path("data/contributions.json")
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {
        "total": 0,
        "active_days": 0,
        "current_streak": 0,
        "longest_streak": 0,
        "busiest_day": {"date": "", "count": 0},
        "months": [
            {"label": m, "count": 0}
            for m in ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        ],
        "weeks": [[{"level": 0, "count": 0} for _ in range(7)] for _ in range(52)],
    }


def reduced_motion_css() -> str:
    return """
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { animation: none !important; opacity: 1 !important; transform: none !important; }
      .num-step { display: none !important; }
      .num-final { visibility: visible !important; }
    }
    """


def render_hero(data: dict) -> str:
    ascii_rows = []
    for i, line in enumerate(PORTRAIT_LINES):
        y = 19.0 + i * 4.65
        style = "" if STATIC else f"opacity:0;animation:rowIn 0.14s ease forwards {0.12 + i * 0.018:.3f}s;"
        ascii_rows.append(
            f'<text class="ascii" x="618" y="{y:.1f}" fill="url(#silverTone)" font-family="{MONO_STACK}" '
            f'font-size="5.2" xml:space="preserve" style="{style}">{escape(line)}</text>'
        )

    rise1 = "" if STATIC else "opacity:0;animation:rise 0.55s cubic-bezier(.22,1,.36,1) forwards 0.05s;"
    rise2 = "" if STATIC else "opacity:0;animation:rise 0.55s cubic-bezier(.22,1,.36,1) forwards 0.18s;"
    rise3 = "" if STATIC else "opacity:0;animation:rise 0.55s cubic-bezier(.22,1,.36,1) forwards 0.30s;"
    rise4 = "" if STATIC else "opacity:0;animation:rise 0.55s cubic-bezier(.22,1,.36,1) forwards 0.42s;"
    pulse = "" if STATIC else "animation:pulse 2.2s ease-in-out infinite;"
    shine_anim = "" if STATIC else (
        '<animateTransform attributeName="gradientTransform" type="translate" '
        'from="-1 0" to="2 0" dur="3.6s" repeatCount="indefinite"/>'
    )

    stats_line = (
        f"{data['total']} commits · {data['active_days']} active days · "
        f"{data['current_streak']}d streak · god-of-automation.vercel.app"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 228" width="860" height="228">
  <defs>
    <clipPath id="heroClip"><rect x="1" y="1" width="858" height="226" rx="16"/></clipPath>
    <linearGradient id="nameShine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="45%" stop-color="{CYAN}"/>
      <stop offset="50%" stop-color="#FFFFFF"/>
      <stop offset="55%" stop-color="{TEAL}"/>
      <stop offset="100%" stop-color="{TEAL}"/>
      {shine_anim}
    </linearGradient>
    <linearGradient id="silverTone" gradientUnits="userSpaceOnUse" x1="0" y1="15" x2="0" y2="225">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="52%" stop-color="#E2E8F0"/>
      <stop offset="100%" stop-color="#CBD5E1"/>
    </linearGradient>
    <radialGradient id="portraitGlow" cx="50%" cy="45%" r="55%">
      <stop offset="0%" stop-color="#F8FAFC" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="{BG}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="borderGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="{BORDER}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="{SILVER}" stop-opacity="0.45"/>
    </linearGradient>
  </defs>
  <style>
    {FONT_CSS}
    .ascii {{ white-space: pre; }}
    .pulse {{ transform-box: fill-box; transform-origin: center; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes rowIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.35; transform: scale(1.45); }} }}
    {reduced_motion_css()}
  </style>
  <rect x="1" y="1" width="858" height="226" rx="16" fill="{BG}" stroke="url(#borderGlow)" stroke-width="1.5"/>

  <g clip-path="url(#heroClip)">
    <rect x="572" y="0" width="288" height="228" fill="url(#portraitGlow)"/>
    <line x1="584" y1="22" x2="584" y2="206" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 4"/>
    {"".join(ascii_rows)}
  </g>

  <circle cx="42" cy="38" r="4" fill="{TEAL}" class="pulse" style="{pulse}"/>
  <text x="54" y="42" fill="{TEAL}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.2">FOUNDER @ GOD OF AUTOMATION · LUCKNOW, IN</text>

  <text x="36" y="102" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="46" font-weight="700" letter-spacing="-1" style="{rise1}">Aryveer</text>
  <text x="36" y="150" fill="url(#nameShine)" font-family="{DISPLAY_STACK}" font-size="46" font-weight="700" letter-spacing="-1" style="{rise2}">Srivastav</text>
  <text x="36" y="182" fill="{MUTED}" font-family="{DISPLAY_STACK}" font-size="14" style="{rise3}">AI Systems Architect · Multi-Agent Pipelines · LLM Evaluations</text>
  <text x="36" y="206" fill="{SILVER}" font-family="{MONO_STACK}" font-size="11" opacity="0.85" style="{rise4}">{escape(stats_line)}</text>
</svg>"""


def render_graph(data: dict) -> str:
    weeks = data["weeks"][-53:]
    cells = []
    start_x, start_y, step = 32, 42, 15
    for col, week in enumerate(weeks):
        delay = 0.70 + col * 0.016
        for row, day in enumerate(week):
            x = start_x + col * step
            y = start_y + row * step
            color = LEVEL_COLORS[min(4, max(0, day["level"]))]
            style = "" if STATIC else f"opacity:0;animation:pop 0.28s ease forwards {delay + row * 0.01:.3f}s;"
            cells.append(
                f'<rect class="cell" x="{x}" y="{y}" width="11.5" height="11.5" rx="2.5" fill="{color}" style="{style}"/>'
            )

    legend = "".join(
        f'<rect x="{748 + i * 16}" y="18" width="11" height="11" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(LEVEL_COLORS)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 164" width="860" height="164">
  <style>
    {FONT_CSS}
    .cell {{ transform-box: fill-box; transform-origin: center; }}
    @keyframes pop {{ from {{ opacity: 0; transform: scale(0.4); }} to {{ opacity: 1; transform: scale(1); }} }}
    {reduced_motion_css()}
  </style>
  <rect x="1" y="1" width="858" height="162" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="32" y="28" fill="{MUTED}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.2">CONTRIBUTION GRAPH · {data['total']} IN THE LAST YEAR</text>
  {legend}
  {"".join(cells)}
</svg>"""


def render_activity(data: dict) -> str:
    months = data["months"][-12:]
    max_val = max((m["count"] for m in months), default=1) or 1
    best_idx = max(range(len(months)), key=lambda i: months[i]["count"]) if months else 0

    bars = []
    base_y = 172
    max_h = 96
    slot = 796 / max(len(months), 1)
    for i, m in enumerate(months):
        h = max(4, round((m["count"] / max_val) * max_h))
        x = 36 + i * slot + (slot - 34) / 2
        y = base_y - h
        is_best = i == best_idx and m["count"] > 0
        fill = CYAN if is_best else "#1E3A5F"
        delay = 1.55 + i * 0.045
        b_style = "" if STATIC else f"transform:scaleY(0);animation:grow 0.45s cubic-bezier(.22,1,.36,1) forwards {delay:.2f}s;"
        bars.append(
            f'<rect class="bar" x="{x:.1f}" y="{y}" width="34" height="{h}" rx="5" fill="{fill}" style="{b_style}"/>'
        )
        bars.append(
            f'<text x="{x + 17:.1f}" y="192" text-anchor="middle" fill="{TEXT if is_best else MUTED}" '
            f'font-family="{MONO_STACK}" font-size="11">{escape(m["label"])}</text>'
        )
        if is_best:
            p_style = "" if STATIC else f"opacity:0;animation:fadeUp 0.35s ease forwards {delay + 0.35:.2f}s;"
            bars.append(
                f'<text x="{x + 17:.1f}" y="{y - 8}" text-anchor="middle" fill="{CYAN}" '
                f'font-family="{MONO_STACK}" font-size="12" font-weight="700" style="{p_style}">{m["count"]}</text>'
            )

    busiest = data["busiest_day"]
    peak_str = f"peak {busiest['count']} ({busiest['date']})" if busiest["count"] > 0 else "peak 0"
    stats = f"{data['active_days']} active days · {data['longest_streak']}d longest streak · {peak_str}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 212" width="860" height="212">
  <style>
    {FONT_CSS}
    .bar {{ transform-box: fill-box; transform-origin: bottom; }}
    @keyframes grow {{ from {{ transform: scaleY(0); }} to {{ transform: scaleY(1); }} }}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    {reduced_motion_css()}
  </style>
  <rect x="1" y="1" width="858" height="210" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="36" y="32" fill="{MUTED}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.2">MONTHLY CADENCE</text>
  <text x="824" y="32" text-anchor="end" fill="{TEXT}" font-family="{MONO_STACK}" font-size="11.5">{escape(stats)}</text>
  <line x1="36" y1="{base_y}" x2="824" y2="{base_y}" stroke="{BORDER}" stroke-width="1"/>
  {"".join(bars)}
</svg>"""


def render_tile(tag: str, number: int, suffix: str, title: str, subtitle: str, accent: str, delay: float) -> str:
    if STATIC:
        num_svg = (
            f'<text x="24" y="102" fill="{accent}" font-family="{DISPLAY_STACK}" '
            f'font-size="46" font-weight="700">{number}{escape(suffix)}</text>'
        )
    else:
        frames = 15
        step_dur = 0.045
        parts = []
        for f in range(frames):
            val = round(number * (f + 1) / frames)
            begin = delay + 0.25 + f * step_dur
            if f < frames - 1:
                parts.append(
                    f'<text class="num-step" x="24" y="102" fill="{accent}" font-family="{DISPLAY_STACK}" '
                    f'font-size="46" font-weight="700" visibility="hidden">{val}{escape(suffix)}'
                    f'<set attributeName="visibility" to="visible" begin="{begin:.2f}s" dur="{step_dur:.3f}s"/></text>'
                )
            else:
                parts.append(
                    f'<text class="num-final" x="24" y="102" fill="{accent}" font-family="{DISPLAY_STACK}" '
                    f'font-size="46" font-weight="700" visibility="hidden">{number}{escape(suffix)}'
                    f'<set attributeName="visibility" to="visible" begin="{begin:.2f}s" fill="freeze"/></text>'
                )
        num_svg = "".join(parts)

    card_anim = "" if STATIC else f"opacity:0;animation:tileIn 0.65s cubic-bezier(.22,1.25,.36,1) forwards {delay:.2f}s;"
    ring_anim = "" if STATIC else f"animation:ring 3.2s ease-out infinite {delay + 0.8:.2f}s;"
    arrow_anim = "" if STATIC else f"animation:nudge 2.4s ease-in-out infinite {delay + 1.0:.2f}s;"
    shine_anim = "" if STATIC else f"animation:shine 4.8s ease-in-out infinite {delay + 1.4:.2f}s;"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 276 184" width="276" height="184">
  <defs>
    <clipPath id="clip"><rect x="2" y="2" width="272" height="180" rx="16"/></clipPath>
    <linearGradient id="gloss" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    {FONT_CSS}
    .card, .ring {{ transform-box: fill-box; transform-origin: center; }}
    @keyframes tileIn {{
      0% {{ opacity: 0; transform: translateY(22px) rotate(-2deg); }}
      70% {{ opacity: 1; transform: translateY(-4px) rotate(0.6deg); }}
      100% {{ opacity: 1; transform: translateY(0) rotate(0deg); }}
    }}
    @keyframes ring {{ 0% {{ transform: scale(1); opacity: 0.75; }} 100% {{ transform: scale(5.5); opacity: 0; }} }}
    @keyframes nudge {{ 0%, 100% {{ transform: translateX(0); }} 50% {{ transform: translateX(5px); }} }}
    @keyframes shine {{ 0% {{ transform: translateX(-260px) skewX(-20deg); }} 35%, 100% {{ transform: translateX(360px) skewX(-20deg); }} }}
    {reduced_motion_css()}
  </style>
  <g class="card" style="{card_anim}">
    <rect x="2" y="2" width="272" height="180" rx="16" fill="{BG}" stroke="{accent}" stroke-opacity="0.45" stroke-width="1.4"/>
    <g clip-path="url(#clip)">
      <circle cx="244" cy="34" r="6" fill="none" stroke="{accent}" stroke-width="1.5" class="ring" style="{ring_anim}"/>
      <circle cx="244" cy="34" r="4" fill="{accent}"/>
      <rect x="0" y="0" width="90" height="184" fill="url(#gloss)" style="{shine_anim}"/>
    </g>
    <text x="24" y="36" fill="{accent}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.4">{escape(tag)}</text>
    {num_svg}
    <text x="24" y="136" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="16" font-weight="600">{escape(title)}</text>
    <text x="24" y="158" fill="{MUTED}" font-family="{DISPLAY_STACK}" font-size="12">{escape(subtitle)}</text>
    <text x="240" y="158" fill="{accent}" font-family="{MONO_STACK}" font-size="16" style="{arrow_anim}">→</text>
  </g>
</svg>"""


def render_repo_card(name: str, desc: str, stack: str, accent: str, delay: float) -> str:
    anim = "" if STATIC else f"opacity:0;animation:fadeUp 0.5s ease forwards {delay:.2f}s;"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 424 114" width="424" height="114">
  <style>
    {FONT_CSS}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    {reduced_motion_css()}
  </style>
  <g style="{anim}">
    <rect x="1" y="1" width="422" height="112" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
    <rect x="1" y="18" width="3.5" height="78" rx="2" fill="{accent}"/>
    <text x="22" y="34" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="16" font-weight="700">{escape(name)}</text>
    <text x="402" y="34" text-anchor="end" fill="{accent}" font-family="{MONO_STACK}" font-size="13">↗</text>
    <text x="22" y="60" fill="{MUTED}" font-family="{DISPLAY_STACK}" font-size="12.5">{escape(desc)}</text>
    <text x="22" y="92" fill="{accent}" font-family="{MONO_STACK}" font-size="11">{escape(stack)}</text>
  </g>
</svg>"""


def main():
    CARDS_DIR.mkdir(exist_ok=True)
    data = load_data()

    (CARDS_DIR / "hero.svg").write_text(render_hero(data), encoding="utf-8")
    (CARDS_DIR / "graph.svg").write_text(render_graph(data), encoding="utf-8")
    (CARDS_DIR / "activity.svg").write_text(render_activity(data), encoding="utf-8")

    # --- 3 HIGHLIGHT TILES (Edit numbers/labels here anytime) ---
    (CARDS_DIR / "tile_systems.svg").write_text(
        render_tile("BUILD · SYSTEMS", 10, "+", "Production Pipelines", "Multi-agent & MCP workflows", CYAN, 2.15),
        encoding="utf-8",
    )
    (CARDS_DIR / "tile_agency.svg").write_text(
        render_tile("GOD OF AUTOMATION", 300, "+", "Leads Routed / Wk", "Autonomous CRM & outreach", TEAL, 2.30),
        encoding="utf-8",
    )
    (CARDS_DIR / "tile_evals.svg").write_text(
        render_tile("EVALS & PROMPTS", 120, "", "Prompt Systems", "Rubrics, harnesses & red-teaming", GOLD, 2.45),
        encoding="utf-8",
    )

    # --- 4 FEATURED PROJECT CARDS (Edit titles/descriptions/stacks here anytime) ---
    repos = [
        (
            "repo_intropro.svg",
            "IntroproAI",
            "Zero-trust hybrid Rust AI Web Browser OS with RAG & sandboxes",
            "Rust · E2B · Cloudflare Tunnels · Python",
            CYAN,
            2.65,
        ),
        (
            "repo_hospital.svg",
            "Autonomous Hospital OS",
            "Automated appointment scheduling, triage & patient follow-ups",
            "Python · Gemini · n8n · WhatsApp API",
            TEAL,
            2.75,
        ),
        (
            "repo_setu.svg",
            "Project Setu",
            "Voice-first multimodal civic grievance routing in local dialects",
            "Multimodal AI · Voice · Routing Pipelines",
            GOLD,
            2.85,
        ),
        (
            "repo_prompts.svg",
            "Enterprise AI Prompt Bundle",
            "120 structured enterprise prompts for deterministic AI systems",
            "Prompt Architecture · JSON · GitHub Pages",
            CYAN,
            2.95,
        ),
    ]
    for filename, name, desc, stack, accent, delay in repos:
        (CARDS_DIR / filename).write_text(render_repo_card(name, desc, stack, accent, delay), encoding="utf-8")

    print(f"Rendered all 10 SVG cards into {CARDS_DIR}/ (STATIC={STATIC})")


if __name__ == "__main__":
    main()
