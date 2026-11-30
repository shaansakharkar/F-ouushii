"""The look of the app. The rules below keep text, menus and inputs readable in BOTH light and dark browser themes."""

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Titillium+Web:wght@400;600;700&display=swap');
html, body, .stApp {background:#15151e !important; color:#ffffff; font-family:'Titillium Web',system-ui,sans-serif;}
header[data-testid="stHeader"] {background:#15151e !important; height:0.5rem;}
header[data-testid="stHeader"] * {color:#ffffff !important;}
#MainMenu, footer, [data-testid="stToolbar"] {visibility:hidden;}
.block-container {max-width:1150px; padding:14px 24px 96px;}
/* ---- readable text everywhere ---- */
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {color:#ffffff !important; font-family:'Titillium Web',sans-serif;}
.stApp p, .stApp li, .stApp label, .stApp span, .stApp summary, .stApp td, .stApp th,
.stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stWidgetLabel"] * {color:#f0f0f4;}
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] * {color:#b8b8c2 !important;}
.stApp b, .stApp strong {color:#ffffff;}
.stMarkdown p {margin:0 0 .5rem;}
/* ---- inputs stay dark and readable ---- */
.stApp [data-baseweb="select"] > div, .stApp [data-baseweb="input"] > div, .stApp [data-baseweb="textarea"],
.stApp [data-baseweb="textarea"] > div, .stApp textarea, .stApp input {background:#1f1f27 !important; color:#ffffff !important; border-color:#4a4a55 !important;}
.stApp [data-baseweb="select"] *, .stApp [data-baseweb="input"] * {color:#ffffff !important;}
[data-baseweb="popover"] *, [data-baseweb="menu"] * {background:#1f1f27 !important; color:#ffffff !important;}
[data-baseweb="tag"] {background:#e10600 !important;}
.stApp [data-testid="stRadio"] label p, .stApp [data-testid="stCheckbox"] label p, .stApp [data-testid="stToggle"] label p {color:#ffffff !important;}
.stApp [data-testid="stExpander"] {border:1px solid #38383f; border-radius:8px;}
.stApp [data-testid="stExpander"] summary * {color:#ffffff !important;}
/* ---- the top menu (our own, numbered) ---- */
[data-testid="stPageLink"] a, a[data-testid="stPageLink-NavLink"] {background:#1f1f27 !important; border:1px solid #4a4a55; border-radius:10px; padding:9px 12px; justify-content:center; text-decoration:none;}
[data-testid="stPageLink"] a *, a[data-testid="stPageLink-NavLink"] * {color:#ffffff !important; font-weight:600; font-size:15px;}
[data-testid="stPageLink"] a:hover, a[data-testid="stPageLink-NavLink"]:hover {border-color:#ffffff;}
[data-testid="stPageLink"] a[aria-current="page"], a[data-testid="stPageLink-NavLink"][aria-current="page"] {background:#e10600 !important; border-color:#e10600;}
/* ---- page titles ---- */
.hero {font:700 clamp(30px,4.6vw,48px)/1.1 'Titillium Web',sans-serif; color:#ffffff; margin:18px 0 10px; letter-spacing:-.01em;}
.hero b {color:#e10600;}
.pt {font:700 clamp(28px,3.4vw,38px)/1.15 'Titillium Web',sans-serif; color:#ffffff; margin:22px 0 4px;}
.pt2 {font:700 24px/1.2 'Titillium Web',sans-serif; color:#ffffff; margin:30px 0 4px;}
.ps {font-size:17.5px; line-height:1.45; color:#d4d4dc; margin:0 0 16px; max-width:70ch;}
.qh {font:700 26px/1.2 'Titillium Web',sans-serif; color:#ffffff; margin:44px 0 10px;}
.qh span {display:inline-block; background:#e10600; color:#fff; border-radius:6px; padding:1px 10px; margin-right:10px; font-size:20px;}
.tx {color:#e6e6ea; font-size:16.5px; max-width:75ch; margin-bottom:14px; line-height:1.5;}
.tx b {color:#ffffff;}
/* ---- cards and numbers ---- */
[data-testid="stMetric"] {background:#1f1f27; border:1px solid #38383f; border-radius:10px; padding:14px 16px;}
[data-testid="stMetricLabel"] p {font-size:14px; color:#c4c4cc !important;}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {font:700 34px/1.1 'Titillium Web',sans-serif; color:#ffffff !important;}
[data-testid="stMetricDelta"] * {color:#c4c4cc !important;}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:#4a4a55 !important; border-radius:10px;}
[data-testid="stImage"] img {border-radius:8px;}
/* ---- tabs as pills ---- */
[data-baseweb="tab-list"] {gap:8px; padding:6px 0 14px; flex-wrap:wrap;}
button[data-baseweb="tab"] {background:#1f1f27; border:1px solid #4a4a55; border-radius:999px; padding:6px 16px; height:auto; margin:0;}
button[data-baseweb="tab"] * {color:#ffffff !important; font-weight:600; font-size:15px;}
button[data-baseweb="tab"][aria-selected="true"] {background:#e10600; border-color:#e10600;}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {display:none;}
/* ---- race page extras ---- */
.pod {border-radius:8px; overflow:hidden; background:#1f1f27; border:1px solid #38383f; border-top:3px solid var(--c,#555);}
.pod img {width:100%; aspect-ratio:16/10; object-fit:cover; display:block;}
.pod div {padding:12px 14px; font-size:13px; color:#b8b8c2;}
.pod b {display:block; font-size:16px; color:#fff;}
.pod em {font-style:normal; font-weight:800; font-size:18px; color:#fff; margin-right:8px;}
.facts {display:grid; grid-template-columns:repeat(3,1fr); gap:10px;}
.facts div {background:#1f1f27; border:1px solid #38383f; border-radius:8px; padding:10px 14px; font-size:12px; text-transform:uppercase; letter-spacing:.05em; color:#b8b8c2;}
.facts b {display:block; font-size:18px; color:#fff; text-transform:none; letter-spacing:0;}
@media (max-width:620px) {.facts {grid-template-columns:1fr 1fr;}}
"""
