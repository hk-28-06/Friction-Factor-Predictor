"""
Visual identity — Friction Factor Predictor

Design brief: deep-graphite instrument panel, the kind of console you'd
find monitoring a real pipeline — dense readouts, a single live signal
color, restrained everything else. The signature element is the pipe
cross-section header: a cutaway showing turbulent flow that visually
answers the app's own question (is this flow smooth or chaotic?).

Palette
  --bg-void      #0B0F14  page background, near-black graphite
  --bg-panel     #131A22  card / panel surface
  --bg-panel-2   #1B242E  raised surface (inputs, hover)
  --line         #26323D  hairline borders
  --text-hi      #E8EDF2  primary text
  --text-mid     #8FA1B0  secondary text / labels
  --text-dim     #4C5D6B  tertiary / disabled
  --signal       #39FF88  neon accent — the live measurement color
  --signal-dim   #1B8F52  muted signal (gridlines, inactive state)
  --warn         #FFB454  transitional-regime amber
  --laminar      #5EC8FF  laminar-regime cyan

Type
  Display : "Space Grotesk"  (headings, big numbers — technical, geometric)
  Body    : "Inter"          (UI text, labels)
  Mono    : "JetBrains Mono" (all numeric readouts — Re, f, coordinates)
"""

THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg-void: #0B0F14;
    --bg-panel: #131A22;
    --bg-panel-2: #1B242E;
    --line: #26323D;
    --text-hi: #E8EDF2;
    --text-mid: #8FA1B0;
    --text-dim: #4C5D6B;
    --signal: #39FF88;
    --signal-dim: #1B8F52;
    --warn: #FFB454;
    --laminar: #5EC8FF;
}

.stApp {
    background: var(--bg-void);
    color: var(--text-hi);
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    letter-spacing: -0.01em;
    color: var(--text-hi) !important;
}

.mono, .stMetric, code, kbd, pre {
    font-family: 'JetBrains Mono', monospace !important;
}

/* Hide default streamlit chrome for a tighter instrument-panel feel */
#MainMenu, footer, header {visibility: hidden;}
.block-container {padding-top: 1.5rem; max-width: 1200px;}

/* Panels */
div[data-testid="stVerticalBlockBorderWrapper"] > div {
    background: var(--bg-panel);
    border: 1px solid var(--line);
    border-radius: 10px;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: var(--bg-panel);
    border: 1px solid var(--line);
    border-radius: 10px;
    padding: 14px 16px;
}
div[data-testid="stMetricLabel"] {
    color: var(--text-mid) !important;
    font-size: 0.72rem !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
div[data-testid="stMetricValue"] {
    color: var(--signal) !important;
    font-family: 'JetBrains Mono', monospace !important;
}

/* Inputs */
.stSlider [data-baseweb="slider"] {
    color: var(--signal);
}
div[data-baseweb="select"] > div, .stNumberInput input, .stTextInput input {
    background: var(--bg-panel-2) !important;
    border-color: var(--line) !important;
    color: var(--text-hi) !important;
}

/* Buttons */
.stButton > button, .stDownloadButton > button {
    background: transparent;
    color: var(--signal);
    border: 1px solid var(--signal-dim);
    border-radius: 8px;
    font-family: 'JetBrains Mono', monospace;
    letter-spacing: 0.02em;
    transition: all 0.15s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    background: rgba(57, 255, 136, 0.08);
    border-color: var(--signal);
    color: var(--signal);
}

/* Tabs */
button[data-baseweb="tab"] {
    font-family: 'Space Grotesk', sans-serif;
    color: var(--text-mid);
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: var(--signal) !important;
}
div[data-baseweb="tab-highlight"] {
    background-color: var(--signal) !important;
}

/* Dataframe */
.stDataFrame {
    border: 1px solid var(--line);
    border-radius: 8px;
}

/* Divider */
hr {
    border-color: var(--line) !important;
}

/* Eyebrow label helper */
.eyebrow {
    font-family: 'JetBrains Mono', monospace;
    color: var(--signal);
    font-size: 0.72rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-bottom: 4px;
}
.subtle {
    color: var(--text-mid);
    font-size: 0.92rem;
}
</style>
"""


def regime_color(regime: str) -> str:
    return {"Laminar": "#5EC8FF", "Transitional": "#FFB454", "Turbulent": "#39FF88"}.get(
        regime, "#39FF88"
    )


HERO_SVG = """
<svg viewBox="0 0 900 160" xmlns="http://www.w3.org/2000/svg" style="width:100%; height:auto; display:block;">
  <defs>
    <linearGradient id="pipeGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1B242E"/>
      <stop offset="100%" stop-color="#0B0F14"/>
    </linearGradient>
  </defs>
  <rect x="0" y="20" width="900" height="120" rx="14" fill="url(#pipeGrad)" stroke="#26323D"/>
  <!-- pipe walls -->
  <line x1="0" y1="30" x2="900" y2="30" stroke="#26323D" stroke-width="2"/>
  <line x1="0" y1="130" x2="900" y2="130" stroke="#26323D" stroke-width="2"/>
  <!-- laminar layer (top) -->
  <g stroke="#5EC8FF" stroke-width="1.6" fill="none" opacity="0.55">
    <path d="M0,40 C120,40 120,40 240,40 C360,40 360,40 480,40 C600,40 600,40 720,40 C840,40 840,40 900,40"/>
  </g>
  <!-- turbulent core (animated eddies) -->
  <g stroke="#39FF88" stroke-width="1.8" fill="none">
    <path d="M0,80 C40,55 80,105 120,80 C160,55 200,105 240,80 C280,55 320,105 360,80 C400,55 440,105 480,80 C520,55 560,105 600,80 C640,55 680,105 720,80 C760,55 800,105 840,80 C860,68 880,92 900,80">
      <animate attributeName="d" dur="3.2s" repeatCount="indefinite"
        values="
        M0,80 C40,55 80,105 120,80 C160,55 200,105 240,80 C280,55 320,105 360,80 C400,55 440,105 480,80 C520,55 560,105 600,80 C640,55 680,105 720,80 C760,55 800,105 840,80 C860,68 880,92 900,80;
        M0,80 C40,105 80,55 120,80 C160,105 200,55 240,80 C280,105 320,55 360,80 C400,105 440,55 480,80 C520,105 560,55 600,80 C640,105 680,55 720,80 C760,105 800,55 840,80 C860,92 880,68 900,80;
        M0,80 C40,55 80,105 120,80 C160,55 200,105 240,80 C280,55 320,105 360,80 C400,55 440,105 480,80 C520,55 560,105 600,80 C640,55 680,105 720,80 C760,55 800,105 840,80 C860,68 880,92 900,80"/>
    </path>
  </g>
  <g stroke="#1B8F52" stroke-width="1.2" fill="none" opacity="0.7">
    <path d="M0,100 C50,75 100,125 150,100 C200,75 250,125 300,100 C350,75 400,125 450,100 C500,75 550,125 600,100 C650,75 700,125 750,100 C800,75 850,125 900,100">
      <animate attributeName="d" dur="2.6s" repeatCount="indefinite"
        values="
        M0,100 C50,75 100,125 150,100 C200,75 250,125 300,100 C350,75 400,125 450,100 C500,75 550,125 600,100 C650,75 700,125 750,100 C800,75 850,125 900,100;
        M0,100 C50,125 100,75 150,100 C200,125 250,75 300,100 C350,125 400,75 450,100 C500,125 550,75 600,100 C650,125 700,75 750,100 C800,125 850,75 900,100;
        M0,100 C50,75 100,125 150,100 C200,75 250,125 300,100 C350,75 400,125 450,100 C500,75 550,125 600,100 C650,75 700,125 750,100 C800,75 850,125 900,100"/>
    </path>
  </g>
  <!-- laminar layer (bottom) -->
  <g stroke="#5EC8FF" stroke-width="1.6" fill="none" opacity="0.55">
    <path d="M0,120 C120,120 120,120 240,120 C360,120 360,120 480,120 C600,120 600,120 720,120 C840,120 840,120 900,120"/>
  </g>
</svg>
"""
