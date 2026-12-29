import base64
import json
import os
from html import escape
from pathlib import Path

STATIC = os.getenv("STATIC", "0") == "1"
CARDS_DIR = Path(os.getenv("CARDS_DIR", "cards"))
FONTS_DIR = Path("fonts")

# --- ELITE DARK OBSIDIAN PALETTE ---
BG = "#0B1120"
SURFACE = "#0F172A"
PANEL = "#071A3D"
BORDER = "#1E293B"
TEXT = "#F8FAFC"
SUBTEXT = "#CBD5E1"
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


def grid_pattern_defs(pattern_id: str = "grid") -> str:
    return f"""<pattern id="{pattern_id}" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="#1E293B" stroke-width="0.6" stroke-opacity="0.35"/>
    </pattern>"""


def render_hero(data: dict) -> str:
    ascii_rows = []
    for i, line in enumerate(PORTRAIT_LINES):
        y = 22.0 + i * 4.75
        style = "" if STATIC else f"opacity:0;animation:rowIn 0.14s ease forwards {0.10 + i * 0.017:.3f}s;"
        ascii_rows.append(
            f'<text class="ascii" x="616" y="{y:.1f}" fill="url(#silverTone)" font-family="{MONO_STACK}" '
            f'font-size="5.2" xml:space="preserve" style="{style}">{escape(line)}</text>'
        )

    rise1 = "" if STATIC else "opacity:0;animation:rise 0.55s cubic-bezier(.22,1,.36,1) forwards 0.05s;"
    rise2 = "" if STATIC else "opacity:0;animation:rise 0.55s cubic-bezier(.22,1,.36,1) forwards 0.17s;"
    rise3 = "" if STATIC else "opacity:0;animation:rise 0.55s cubic-bezier(.22,1,.36,1) forwards 0.29s;"
    rise4 = "" if STATIC else "opacity:0;animation:rise 0.55s cubic-bezier(.22,1,.36,1) forwards 0.40s;"
    rise5 = "" if STATIC else "opacity:0;animation:rise 0.55s cubic-bezier(.22,1,.36,1) forwards 0.52s;"
    pulse = "" if STATIC else "animation:pulse 2.2s ease-in-out infinite;"
    scan_style = "" if STATIC else "animation:scan 4.8s ease-in-out infinite 0.9s;"
    shine_anim = "" if STATIC else (
        '<animateTransform attributeName="gradientTransform" type="translate" '
        'from="-1 0" to="2 0" dur="3.6s" repeatCount="indefinite"/>'
    )

    stats_line = (
        f"{data['total']} commits (365d) · {data['active_days']} active days · "
        f"{data['current_streak']}d streak · {data['longest_streak']}d best"
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 244" width="860" height="244">
  <defs>
    {grid_pattern_defs("heroGrid")}
    <clipPath id="heroClip"><rect x="1" y="1" width="858" height="242" rx="16"/></clipPath>
    <linearGradient id="nameShine" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="44%" stop-color="{CYAN}"/>
      <stop offset="50%" stop-color="#FFFFFF"/>
      <stop offset="56%" stop-color="{TEAL}"/>
      <stop offset="100%" stop-color="{TEAL}"/>
      {shine_anim}
    </linearGradient>
    <linearGradient id="silverTone" gradientUnits="userSpaceOnUse" x1="0" y1="16" x2="0" y2="236">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="55%" stop-color="#E2E8F0"/>
      <stop offset="100%" stop-color="#CBD5E1"/>
    </linearGradient>
    <radialGradient id="portraitGlow" cx="50%" cy="46%" r="54%">
      <stop offset="0%" stop-color="#F8FAFC" stop-opacity="0.11"/>
      <stop offset="65%" stop-color="{CYAN}" stop-opacity="0.03"/>
      <stop offset="100%" stop-color="{BG}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="leftGlow" cx="15%" cy="20%" r="55%">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{BG}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="scanBeam" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="{CYAN}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="borderGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="{BORDER}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{SILVER}" stop-opacity="0.45"/>
    </linearGradient>
  </defs>
  <style>
    {FONT_CSS}
    .ascii {{ white-space: pre; }}
    .pulse {{ transform-box: fill-box; transform-origin: center; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes rowIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; transform: scale(1); }} 50% {{ opacity: 0.3; transform: scale(1.5); }} }}
    @keyframes scan {{ 0% {{ transform: translateY(-28px); opacity: 0; }} 15% {{ opacity: 1; }} 85% {{ opacity: 1; }} 100% {{ transform: translateY(246px); opacity: 0; }} }}
    {reduced_motion_css()}
  </style>
  <rect x="1" y="1" width="858" height="242" rx="16" fill="{BG}" stroke="url(#borderGlow)" stroke-width="1.5"/>

  <g clip-path="url(#heroClip)">
    <rect x="1" y="1" width="858" height="242" fill="url(#heroGrid)"/>
    <rect x="0" y="0" width="580" height="244" fill="url(#leftGlow)"/>
    <rect x="572" y="0" width="288" height="244" fill="url(#portraitGlow)"/>
    <line x1="582" y1="20" x2="582" y2="224" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 4"/>
    {"".join(ascii_rows)}
    <rect x="583" y="0" width="276" height="22" fill="url(#scanBeam)" style="{scan_style}"/>
  </g>

  <circle cx="40" cy="36" r="4" fill="{TEAL}" class="pulse" style="{pulse}"/>
  <text x="52" y="40" fill="{TEAL}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.2">FOUNDER @ GOD OF AUTOMATION · LUCKNOW, IN</text>

  <text x="36" y="96" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="46" font-weight="700" letter-spacing="-1" style="{rise1}">Aryveer</text>
  <text x="36" y="142" fill="url(#nameShine)" font-family="{DISPLAY_STACK}" font-size="46" font-weight="700" letter-spacing="-1" style="{rise2}">Srivastav</text>
  <text x="36" y="172" fill="{SUBTEXT}" font-family="{DISPLAY_STACK}" font-size="13.5" font-weight="500" style="{rise3}">AI Systems Architect · Full-Stack AI/ML · Cyber-Resilience Advocate</text>
  <text x="36" y="196" fill="{MUTED}" font-family="{MONO_STACK}" font-size="11" style="{rise4}">{escape(stats_line)}</text>

  <g style="{rise5}">
    <rect x="36" y="210" width="212" height="21" rx="6" fill="{PANEL}" stroke="{CYAN}" stroke-opacity="0.35" stroke-width="1"/>
    <text x="46" y="224" fill="{CYAN}" font-family="{MONO_STACK}" font-size="10">god-of-automation.vercel.app</text>
    <rect x="256" y="210" width="154" height="21" rx="6" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>
    <text x="266" y="224" fill="{SILVER}" font-family="{MONO_STACK}" font-size="10">B.Tech CSE @ BBDNIIT</text>
    <rect x="418" y="210" width="144" height="21" rx="6" fill="{SURFACE}" stroke="{GOLD}" stroke-opacity="0.35" stroke-width="1"/>
    <text x="428" y="224" fill="{GOLD}" font-family="{MONO_STACK}" font-size="10">NISM / SEBI 100%</text>
  </g>
</svg>"""


def render_graph(data: dict) -> str:
    weeks = data["weeks"][-53:]
    cells = []
    start_x, start_y, step = 32, 44, 15
    for col, week in enumerate(weeks):
        delay = 0.65 + col * 0.015
        for row, day in enumerate(week):
            x = start_x + col * step
            y = start_y + row * step
            color = LEVEL_COLORS[min(4, max(0, day["level"]))]
            style = "" if STATIC else f"opacity:0;animation:pop 0.28s ease forwards {delay + row * 0.01:.3f}s;"
            cells.append(
                f'<rect class="cell" x="{x}" y="{y}" width="11.5" height="11.5" rx="2.5" fill="{color}" style="{style}"/>'
            )

    legend = "".join(
        f'<rect x="{744 + i * 16}" y="19" width="11" height="11" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(LEVEL_COLORS)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 168" width="860" height="168">
  <style>
    {FONT_CSS}
    .cell {{ transform-box: fill-box; transform-origin: center; }}
    @keyframes pop {{ from {{ opacity: 0; transform: scale(0.35); }} to {{ opacity: 1; transform: scale(1); }} }}
    {reduced_motion_css()}
  </style>
  <rect x="1" y="1" width="858" height="166" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="32" y="29" fill="{MUTED}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.2">CONTRIBUTION MATRIX · {data['total']} IN THE LAST YEAR</text>
  <text x="736" y="28" text-anchor="end" fill="{MUTED}" font-family="{MONO_STACK}" font-size="9.5">Less</text>
  {legend}
  <text x="828" y="28" fill="{MUTED}" font-family="{MONO_STACK}" font-size="9.5">More</text>
  {"".join(cells)}
</svg>"""


def render_activity(data: dict) -> str:
    months = data["months"][-12:]
    max_val = max((m["count"] for m in months), default=1) or 1
    best_idx = max(range(len(months)), key=lambda i: months[i]["count"]) if months else 0

    bars = []
    base_y = 174
    max_h = 96
    slot = 796 / max(len(months), 1)
    for i, m in enumerate(months):
        h = max(4, round((m["count"] / max_val) * max_h))
        x = 36 + i * slot + (slot - 34) / 2
        y = base_y - h
        is_best = i == best_idx and m["count"] > 0
        fill = "url(#bestBar)" if is_best else "#1E3A5F"
        delay = 1.45 + i * 0.045
        b_style = "" if STATIC else f"transform:scaleY(0);animation:grow 0.48s cubic-bezier(.22,1,.36,1) forwards {delay:.2f}s;"
        bars.append(
            f'<rect class="bar" x="{x:.1f}" y="{y}" width="34" height="{h}" rx="5" fill="{fill}" style="{b_style}"/>'
        )
        bars.append(
            f'<text x="{x + 17:.1f}" y="194" text-anchor="middle" fill="{TEXT if is_best else MUTED}" '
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

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 216" width="860" height="216">
  <defs>
    <linearGradient id="bestBar" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="100%" stop-color="{TEAL}"/>
    </linearGradient>
  </defs>
  <style>
    {FONT_CSS}
    .bar {{ transform-box: fill-box; transform-origin: bottom; }}
    @keyframes grow {{ from {{ transform: scaleY(0); }} to {{ transform: scaleY(1); }} }}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(6px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    {reduced_motion_css()}
  </style>
  <rect x="1" y="1" width="858" height="214" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="36" y="32" fill="{MUTED}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.2">MONTHLY CADENCE</text>
  <text x="824" y="32" text-anchor="end" fill="{TEXT}" font-family="{MONO_STACK}" font-size="11.5">{escape(stats)}</text>
  <line x1="36" y1="78" x2="824" y2="78" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 4" stroke-opacity="0.6"/>
  <line x1="36" y1="126" x2="824" y2="126" stroke="{BORDER}" stroke-width="0.7" stroke-dasharray="3 4" stroke-opacity="0.6"/>
  <line x1="36" y1="{base_y}" x2="824" y2="{base_y}" stroke="{BORDER}" stroke-width="1"/>
  {"".join(bars)}
</svg>"""


def render_tile(
    tag: str,
    number: int,
    suffix: str,
    title: str,
    subtitle: str,
    footnote: str,
    accent: str,
    delay: float,
    use_commas: bool = False,
) -> str:
    fmt = (lambda n: f"{n:,}") if use_commas else (lambda n: str(n))
    if STATIC:
        num_svg = (
            f'<text x="22" y="96" fill="{accent}" font-family="{DISPLAY_STACK}" '
            f'font-size="42" font-weight="700">{fmt(number)}{escape(suffix)}</text>'
        )
    else:
        frames = 16
        step_dur = 0.042
        parts = []
        for f in range(frames):
            val = round(number * (f + 1) / frames)
            begin = delay + 0.25 + f * step_dur
            if f < frames - 1:
                parts.append(
                    f'<text class="num-step" x="22" y="96" fill="{accent}" font-family="{DISPLAY_STACK}" '
                    f'font-size="42" font-weight="700" visibility="hidden">{fmt(val)}{escape(suffix)}'
                    f'<set attributeName="visibility" to="visible" begin="{begin:.2f}s" dur="{step_dur:.3f}s"/></text>'
                )
            else:
                parts.append(
                    f'<text class="num-final" x="22" y="96" fill="{accent}" font-family="{DISPLAY_STACK}" '
                    f'font-size="42" font-weight="700" visibility="hidden">{fmt(number)}{escape(suffix)}'
                    f'<set attributeName="visibility" to="visible" begin="{begin:.2f}s" fill="freeze"/></text>'
                )
        num_svg = "".join(parts)

    card_anim = "" if STATIC else f"opacity:0;animation:tileIn 0.65s cubic-bezier(.22,1.25,.36,1) forwards {delay:.2f}s;"
    ring_anim = "" if STATIC else f"animation:ring 3.2s ease-out infinite {delay + 0.8:.2f}s;"
    arrow_anim = "" if STATIC else f"animation:nudge 2.4s ease-in-out infinite {delay + 1.0:.2f}s;"
    shine_anim = "" if STATIC else f"animation:shine 5.2s ease-in-out infinite {delay + 1.4:.2f}s;"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 276 196" width="276" height="196">
  <defs>
    <clipPath id="clip"><rect x="2" y="2" width="272" height="192" rx="16"/></clipPath>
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
    <rect x="2" y="2" width="272" height="192" rx="16" fill="{BG}" stroke="{accent}" stroke-opacity="0.45" stroke-width="1.4"/>
    <g clip-path="url(#clip)">
      <circle cx="244" cy="32" r="6" fill="none" stroke="{accent}" stroke-width="1.5" class="ring" style="{ring_anim}"/>
      <circle cx="244" cy="32" r="4" fill="{accent}"/>
      <rect x="0" y="0" width="90" height="196" fill="url(#gloss)" style="{shine_anim}"/>
    </g>
    <text x="22" y="34" fill="{accent}" font-family="{MONO_STACK}" font-size="10.5" letter-spacing="1.4">{escape(tag)}</text>
    {num_svg}
    <text x="22" y="128" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="15.5" font-weight="700">{escape(title)}</text>
    <text x="22" y="149" fill="{MUTED}" font-family="{DISPLAY_STACK}" font-size="11.5">{escape(subtitle)}</text>
    <line x1="22" y1="163" x2="254" y2="163" stroke="{BORDER}" stroke-width="1"/>
    <text x="22" y="180" fill="{SILVER}" font-family="{MONO_STACK}" font-size="9.5">{escape(footnote)}</text>
    <text x="242" y="181" fill="{accent}" font-family="{MONO_STACK}" font-size="14" style="{arrow_anim}">→</text>
  </g>
</svg>"""


def render_experience() -> str:
    roles = [
        (
            "Founder & Lead AI Systems Architect",
            "God Of Automation",
            "2025 – Present · Remote / India",
            "Shipped 10+ production LLM, RAG, MCP & multi-agent workflows (Hospital OS, Lead Routing);",
            "leads AI & Cyber-Resilience literacy on phishing, deepfake & social-engineering defense.",
            CYAN,
        ),
        (
            "AI Model Evaluator (Contract)",
            "Micro1 & Innodata",
            "2026 · Remote",
            "Evaluated, benchmarked & red-teamed frontier LLMs across reasoning, code generation,",
            "safety boundaries, gold reference tasks, hidden rubrics & automated pytest harnesses.",
            GOLD,
        ),
        (
            "Artificial Intelligence Intern",
            "Clinchstack Solutions",
            "Feb 2026 – Mar 2026 · Remote",
            "Architected enterprise Python & LangChain automation pipelines, REST APIs, and",
            "standardized backend prompt execution frameworks for high-availability delivery.",
            TEAL,
        ),
        (
            "Fundraising & Tech Outreach Volunteer",
            "Sai Sukh Hari Foundation (Project Lakshay)",
            "2026 · Lucknow, India",
            "Built regional-language Gemini + n8n donor routing pipelines and mobilized community",
            "campaigns funding rural child education, healthcare access, nutrition & women's well-being.",
            SILVER,
        ),
    ]

    items_svg = []
    for idx, (role, org, period, line1, line2, accent) in enumerate(roles):
        y = 58 + idx * 72
        delay = 2.55 + idx * 0.12
        row_style = "" if STATIC else f"opacity:0;animation:slideIn 0.5s cubic-bezier(.22,1,.36,1) forwards {delay:.2f}s;"
        dot_style = "" if STATIC else f"animation:nodePulse 2.8s ease-in-out infinite {delay + 0.5:.2f}s;"
        items_svg.append(
            f'<g style="{row_style}">'
            f'  <circle cx="42" cy="{y + 12}" r="5" fill="{accent}" class="node" style="{dot_style}"/>'
            f'  <rect x="64" y="{y - 4}" width="764" height="60" rx="10" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
            f'  <rect x="64" y="{y + 4}" width="3" height="44" rx="1.5" fill="{accent}"/>'
            f'  <text x="80" y="{y + 14}" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="13.5" font-weight="700">{escape(role)}</text>'
            f'  <text x="814" y="{y + 14}" text-anchor="end" fill="{accent}" font-family="{MONO_STACK}" font-size="10.5">{escape(org)} · {escape(period)}</text>'
            f'  <text x="80" y="{y + 33}" fill="{SUBTEXT}" font-family="{DISPLAY_STACK}" font-size="11.5">{escape(line1)}</text>'
            f'  <text x="80" y="{y + 48}" fill="{MUTED}" font-family="{DISPLAY_STACK}" font-size="11.5">{escape(line2)}</text>'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 356" width="860" height="356">
  <defs>
    <linearGradient id="railGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="40%" stop-color="{GOLD}"/>
      <stop offset="75%" stop-color="{TEAL}"/>
      <stop offset="100%" stop-color="{SILVER}"/>
    </linearGradient>
  </defs>
  <style>
    {FONT_CSS}
    .node {{ transform-box: fill-box; transform-origin: center; }}
    @keyframes slideIn {{ from {{ opacity: 0; transform: translateX(-12px); }} to {{ opacity: 1; transform: translateX(0); }} }}
    @keyframes nodePulse {{ 0%, 100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.35); opacity: 0.65; }} }}
    {reduced_motion_css()}
  </style>
  <rect x="1" y="1" width="858" height="354" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="32" y="32" fill="{MUTED}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.4">EXPERIENCE &amp; LEADERSHIP</text>
  <text x="828" y="32" text-anchor="end" fill="{CYAN}" font-family="{MONO_STACK}" font-size="10.5">SYSTEMS · EVALS · CIVIC IMPACT</text>
  <line x1="42" y1="68" x2="42" y2="290" stroke="url(#railGrad)" stroke-width="2" stroke-opacity="0.55"/>
  {"".join(items_svg)}
</svg>"""


def render_repo_card(
    badge: str,
    name: str,
    line1: str,
    line2: str,
    stack: str,
    accent: str,
    delay: float,
) -> str:
    anim = "" if STATIC else f"opacity:0;animation:fadeUp 0.5s cubic-bezier(.22,1,.36,1) forwards {delay:.2f}s;"
    arrow_anim = "" if STATIC else f"animation:diag 2.6s ease-in-out infinite {delay + 0.8:.2f}s;"
    badge_w = max(84, int(len(badge) * 6.4 + 18))

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 424 148" width="424" height="148">
  <style>
    {FONT_CSS}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(12px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes diag {{ 0%, 100% {{ transform: translate(0, 0); }} 50% {{ transform: translate(3px, -3px); }} }}
    {reduced_motion_css()}
  </style>
  <g style="{anim}">
    <rect x="1" y="1" width="422" height="146" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
    <rect x="1" y="20" width="3.5" height="108" rx="2" fill="{accent}"/>
    <rect x="22" y="16" width="{badge_w}" height="19" rx="5" fill="{SURFACE}" stroke="{accent}" stroke-opacity="0.45" stroke-width="1"/>
    <text x="31" y="29" fill="{accent}" font-family="{MONO_STACK}" font-size="9.5" letter-spacing="0.8">{escape(badge)}</text>
    <text x="402" y="30" text-anchor="end" fill="{accent}" font-family="{MONO_STACK}" font-size="14" style="{arrow_anim}">↗</text>

    <text x="22" y="58" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="16" font-weight="700">{escape(name)}</text>
    <text x="22" y="80" fill="{SUBTEXT}" font-family="{DISPLAY_STACK}" font-size="12">{escape(line1)}</text>
    <text x="22" y="97" fill="{MUTED}" font-family="{DISPLAY_STACK}" font-size="12">{escape(line2)}</text>

    <line x1="22" y1="112" x2="402" y2="112" stroke="{BORDER}" stroke-width="1"/>
    <text x="22" y="131" fill="{accent}" font-family="{MONO_STACK}" font-size="10.5">{escape(stack)}</text>
  </g>
</svg>"""


def render_stack() -> str:
    categories = [
        (
            "AI, LLMS & EVALS",
            CYAN,
            ["Python", "LangGraph", "LangChain", "MCP", "RAG", "Embeddings", "pytest Evals", "Red-Teaming", "Gemini API", "Ollama", "Prompts"],
        ),
        (
            "BACKEND & CLOUD",
            TEAL,
            ["FastAPI", "Java", "Spring Boot", "Kafka", "Rust", "PostgreSQL", "pgvector", "Supabase", "Redis", "Docker", "AWS", "Cloudflare"],
        ),
        (
            "FRONTEND & OPS",
            GOLD,
            ["Next.js", "React", "TypeScript", "Tailwind CSS", "Angular", "n8n", "Zapier", "REST APIs", "Webhooks", "WhatsApp API"],
        ),
        (
            "DATA & SECURITY",
            SILVER,
            ["SQL", "JSON Pipelines", "Tableau", "Power BI", "Predictive AI", "Phishing Defense", "Deepfake Literacy", "Civic-Tech"],
        ),
    ]

    rows_svg = []
    for r_idx, (label, accent, items) in enumerate(categories):
        y = 60 + r_idx * 48
        row_delay = 3.25 + r_idx * 0.10
        row_style = "" if STATIC else f"opacity:0;animation:fadeUp 0.45s ease forwards {row_delay:.2f}s;"
        pills = []
        cx = 152
        for item in items:
            pw = max(36, int(len(item) * 5.65 + 12))
            if cx + pw > 836:
                break
            pills.append(
                f'<rect x="{cx}" y="{y - 13}" width="{pw}" height="23" rx="6" fill="{SURFACE}" '
                f'stroke="{accent}" stroke-opacity="0.34" stroke-width="1"/>'
                f'<text x="{cx + pw / 2:.1f}" y="{y + 2}" text-anchor="middle" fill="{TEXT}" '
                f'font-family="{MONO_STACK}" font-size="9.5">{escape(item)}</text>'
            )
            cx += pw + 5

        rows_svg.append(
            f'<g style="{row_style}">'
            f'  <text x="28" y="{y + 2}" fill="{accent}" font-family="{MONO_STACK}" font-size="10" font-weight="700" letter-spacing="0.8">{escape(label)}</text>'
            f'  {"".join(pills)}'
            f"</g>"
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 248" width="860" height="248">
  <style>
    {FONT_CSS}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    {reduced_motion_css()}
  </style>
  <rect x="1" y="1" width="858" height="246" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="28" y="30" fill="{MUTED}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.4">TECHNICAL ARCHITECTURE &amp; CAPABILITIES</text>
  <text x="832" y="30" text-anchor="end" fill="{TEAL}" font-family="{MONO_STACK}" font-size="10.5">PRODUCTION STACK</text>
  <line x1="28" y1="40" x2="832" y2="40" stroke="{BORDER}" stroke-width="0.9"/>
  {"".join(rows_svg)}
</svg>"""


def render_achievements() -> str:
    summits = [
        ("Neoteric Summit USA", "Hofstra University, New York · Selected Delegate (2026)", CYAN),
        ("Aspire Leaders Program", "Cohort 4 Global Fellow · Aspire Institute", TEAL),
        ("McKinsey & Co. Forward Program", "Executive Problem-Solving & Digital Leadership", GOLD),
        ("GITEX AI Asia", "Global Enterprise AI & Emerging Tech Ecosystem", CYAN),
        ("Istanbul International MUN (IMUN)", "Multilateral Policy & Human Rights Drafting", SILVER),
        ("Int'l Innovative Future Summit", "National Leadership, Innovation & Awards Convening", TEAL),
    ]

    sims = [
        "AWS APAC Solutions Architecture (Forage)",
        "JPMorgan Chase Software Engineering (Forage)",
        "Tata GenAI-Powered Data Analytics (Forage)",
        "Deloitte Australia Cyber Security & Data Analytics (Forage)",
    ]

    left_svg = []
    for i, (title, sub, accent) in enumerate(summits):
        y = 66 + i * 38
        delay = 3.55 + i * 0.06
        style = "" if STATIC else f"opacity:0;animation:fadeUp 0.4s ease forwards {delay:.2f}s;"
        left_svg.append(
            f'<g style="{style}">'
            f'  <circle cx="38" cy="{y - 4}" r="3.2" fill="{accent}"/>'
            f'  <text x="50" y="{y}" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="12.5" font-weight="700">{escape(title)}</text>'
            f'  <text x="50" y="{y + 15}" fill="{MUTED}" font-family="{DISPLAY_STACK}" font-size="11">{escape(sub)}</text>'
            f"</g>"
        )

    right_style = "" if STATIC else "opacity:0;animation:fadeUp 0.5s ease forwards 3.70s;"
    sims_svg = "".join(
        f'<text x="470" y="{222 + i * 18}" fill="{SUBTEXT}" font-family="{MONO_STACK}" font-size="10">▸ {escape(s)}</text>'
        for i, s in enumerate(sims)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 304" width="860" height="304">
  <style>
    {FONT_CSS}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    {reduced_motion_css()}
  </style>
  <rect x="1" y="1" width="858" height="302" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.2"/>
  <text x="32" y="32" fill="{MUTED}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.4">GLOBAL SUMMITS &amp; FELLOWSHIPS</text>
  <text x="456" y="32" fill="{MUTED}" font-family="{MONO_STACK}" font-size="11" letter-spacing="1.4">EDUCATION &amp; CREDENTIALS</text>
  <line x1="32" y1="44" x2="828" y2="44" stroke="{BORDER}" stroke-width="0.9"/>
  <line x1="436" y1="54" x2="436" y2="286" stroke="{BORDER}" stroke-width="1" stroke-dasharray="3 4"/>

  {"".join(left_svg)}

  <g style="{right_style}">
    <rect x="456" y="56" width="372" height="72" rx="10" fill="{SURFACE}" stroke="{CYAN}" stroke-opacity="0.35" stroke-width="1"/>
    <text x="470" y="76" fill="{CYAN}" font-family="{MONO_STACK}" font-size="9.5" letter-spacing="1.0">ACADEMICS</text>
    <text x="470" y="95" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="13" font-weight="700">B.Tech in Computer Science &amp; Engineering</text>
    <text x="470" y="112" fill="{MUTED}" font-family="{DISPLAY_STACK}" font-size="11">BBDNIIT, Lucknow · Prior CS: UoPeople &amp; Lucknow Univ.</text>

    <rect x="456" y="138" width="372" height="52" rx="10" fill="{SURFACE}" stroke="{GOLD}" stroke-opacity="0.45" stroke-width="1"/>
    <text x="470" y="158" fill="{GOLD}" font-family="{MONO_STACK}" font-size="9.5" letter-spacing="1.0">CERTIFICATION · 100% SCORE (50/50)</text>
    <text x="470" y="177" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="12.5" font-weight="700">NISM / SEBI Investor Awareness Test (Jan 2026)</text>

    <text x="456" y="206" fill="{TEAL}" font-family="{MONO_STACK}" font-size="9.5" letter-spacing="1.0">INDUSTRY JOB SIMULATIONS</text>
    {sims_svg}
  </g>
</svg>"""


def render_cta_button(label: str, sub: str, accent: str, delay: float) -> str:
    anim = "" if STATIC else f"opacity:0;animation:fadeUp 0.45s ease forwards {delay:.2f}s;"
    shine = "" if STATIC else f"animation:shine 5.5s ease-in-out infinite {delay + 1.2:.2f}s;"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 206 58" width="206" height="58">
  <defs>
    <clipPath id="bclip"><rect x="1" y="1" width="204" height="56" rx="12"/></clipPath>
    <linearGradient id="bgloss" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <style>
    {FONT_CSS}
    @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    @keyframes shine {{ 0% {{ transform: translateX(-180px) skewX(-20deg); }} 35%, 100% {{ transform: translateX(260px) skewX(-20deg); }} }}
    {reduced_motion_css()}
  </style>
  <g style="{anim}">
    <rect x="1" y="1" width="204" height="56" rx="12" fill="{BG}" stroke="{accent}" stroke-opacity="0.5" stroke-width="1.2"/>
    <g clip-path="url(#bclip)">
      <rect x="0" y="0" width="64" height="58" fill="url(#bgloss)" style="{shine}"/>
    </g>
    <text x="16" y="25" fill="{TEXT}" font-family="{DISPLAY_STACK}" font-size="13" font-weight="700">{escape(label)}</text>
    <text x="16" y="43" fill="{MUTED}" font-family="{MONO_STACK}" font-size="9.5">{escape(sub)}</text>
    <text x="190" y="34" text-anchor="end" fill="{accent}" font-family="{MONO_STACK}" font-size="14">↗</text>
  </g>
</svg>"""


def main():
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    data = load_data()

    # 1. Core live cards
    (CARDS_DIR / "hero.svg").write_text(render_hero(data), encoding="utf-8")
    (CARDS_DIR / "graph.svg").write_text(render_graph(data), encoding="utf-8")
    (CARDS_DIR / "activity.svg").write_text(render_activity(data), encoding="utf-8")

    # 2. Three animated impact tiles
    (CARDS_DIR / "tile_systems.svg").write_text(
        render_tile(
            "AI INFRASTRUCTURE",
            10,
            "+",
            "Production Pipelines",
            "Multi-agent, RAG & MCP systems",
            "4h -> <5s latency · 300+ leads/wk",
            CYAN,
            2.05,
        ),
        encoding="utf-8",
    )
    (CARDS_DIR / "tile_agency.svg").write_text(
        render_tile(
            "GOD OF AUTOMATION",
            5000,
            "+",
            "Weekly Touchpoints",
            "3x engagement · 22% higher conv.",
            "15–20 hrs/wk saved · 4–5h -> <30m",
            TEAL,
            2.20,
            use_commas=True,
        ),
        encoding="utf-8",
    )
    (CARDS_DIR / "tile_evals.svg").write_text(
        render_tile(
            "EVALS & PROMPTS",
            120,
            "",
            "Prompt Systems",
            "35% less hallucination · -40% errs",
            "pytest harnesses · Red-Teaming",
            GOLD,
            2.35,
        ),
        encoding="utf-8",
    )

    # 3. Experience timeline
    (CARDS_DIR / "experience.svg").write_text(render_experience(), encoding="utf-8")

    # 4. Eight featured engineering, civic-tech & systems cards (4 clean rows of 2)
    repos = [
        (
            "repo_hospital.svg",
            "FLAGSHIP · HEALTH-AI",
            "Autonomous Hospital OS",
            "Autonomous healthcare operations & patient communication engine",
            "automating scheduling, triage routing & care-plan follow-ups.",
            "Python · Gemini 2.0 · n8n · WhatsApp API",
            TEAL,
            2.80,
        ),
        (
            "repo_lead_engine.svg",
            "PRODUCTION · 3X ENGAGEMENT",
            "Autonomous Lead & Outreach Engine",
            "Real-time lead qualification (<5s latency, 300+ leads/wk) &",
            "5,000+ personalized touchpoints/wk with human-in-the-loop guards.",
            "Python · FastAPI · LangGraph · MCP · n8n",
            CYAN,
            2.88,
        ),
        (
            "repo_setu.svg",
            "CIVIC-TECH · VOICE AI",
            "Project Setu — Civic Grievance AI",
            "Voice-first civic grievance platform capturing citizen reports in",
            "regional languages & auto-routing structured cases to officials.",
            "Multimodal AI · Voice Processing · Routing",
            GOLD,
            2.96,
        ),
        (
            "repo_prompts.svg",
            "OPEN SOURCE · 120 PROMPTS",
            "Enterprise AI Prompt Systems",
            "Published 120-prompt enterprise AI library covering system design,",
            "deterministic workflows & evals (-35% hallucination, -40% errs).",
            "Prompt Architecture · JSON · GitHub · Notion",
            CYAN,
            3.04,
        ),
        (
            "repo_transactions.svg",
            "DISTRIBUTED · JPMORGAN SIM",
            "Distributed Transaction Processing",
            "Kafka-integrated Spring Boot microservices with event-driven",
            "transaction validation, SQL persistence & REST API workflows.",
            "Java · Spring Boot · Kafka · SQL · REST",
            TEAL,
            3.12,
        ),
        (
            "repo_aws.svg",
            "CLOUD · AWS APAC SIM",
            "AWS Scalable Infrastructure",
            "Elastic Beanstalk cloud architecture engineered for automated",
            "load balancing, high reliability & cost-efficient deployments.",
            "AWS · Elastic Beanstalk · EC2 · S3 · RDS",
            GOLD,
            3.20,
        ),
        (
            "repo_genai_analytics.svg",
            "GENAI · TATA iQ SIM",
            "GenAI Predictive Analytics",
            "GenAI-assisted predictive analytics & agentic AI automation",
            "supporting scalable, responsible financial-service operations.",
            "GenAI · Agentic AI · Predictive Analytics",
            CYAN,
            3.28,
        ),
        (
            "repo_cyber.svg",
            "SECOPS · DELOITTE SIM",
            "Cyber Threat & Log Analysis",
            "Structured web activity log forensics, suspicious-user tracking",
            "& anomaly detection methodologies for cybersecurity operations.",
            "Log Forensics · Anomaly Detection · SecOps",
            SILVER,
            3.36,
        ),
    ]
    for filename, badge, name, l1, l2, stack, accent, delay in repos:
        (CARDS_DIR / filename).write_text(
            render_repo_card(badge, name, l1, l2, stack, accent, delay),
            encoding="utf-8",
        )

    # 5. Tech Stack & Achievements
    (CARDS_DIR / "stack.svg").write_text(render_stack(), encoding="utf-8")
    (CARDS_DIR / "achievements.svg").write_text(render_achievements(), encoding="utf-8")

    # 6. Clickable bottom CTA row
    buttons = [
        ("btn_site.svg", "God Of Automation", "god-of-automation.vercel.app", CYAN, 3.85),
        ("btn_linkedin.svg", "LinkedIn", "Connect & Collaborate", TEAL, 3.93),
        ("btn_email.svg", "Email Me", "aryveersrivastava@gmail.com", GOLD, 4.01),
        ("btn_repos.svg", "All Repositories", "github.com/aryveersrivastava", SILVER, 4.09),
    ]
    for filename, label, sub, accent, delay in buttons:
        (CARDS_DIR / filename).write_text(render_cta_button(label, sub, accent, delay), encoding="utf-8")

    print(f"Rendered all 21 SVG cards into {CARDS_DIR}/ (STATIC={STATIC})")


if __name__ == "__main__":
    main()
