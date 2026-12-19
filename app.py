"""FINRESUME UI: Streamlit app styled with assets/style.css (Midnight / Sky themes)."""
import html
from pathlib import Path

import streamlit as st

from analyzer import analyze
from resume_parser import extract_text
from skills_db import DOMAINS

ROOT = Path(__file__).parent
def _load_css() -> str:
    """Look in assets/ first, then next to app.py; the raw file may still contain pasted junk after the CSS."""
    for p in (ROOT / "assets" / "style.css", ROOT / "style.css"):
        if p.exists():
            css = p.read_text(encoding="utf-8")
            return css.split("```")[0]          # drop anything pasted after the real CSS
    return ""                                   # app still runs, just unstyled


CSS = _load_css()
def E(x):
    """Escape for HTML; DSEG14 has no '&' glyph, so write it out."""
    return html.escape(str(x).replace(" & ", " and ").replace("&", "and"))

# Page-level colours (Streamlit's own background lives outside .finresume-app)
PAGE = {
    "dark": {"bg": "#0f1622", "ink": "#e8ecf2", "muted": "#9aa7b8", "raised": "#1c283b", "line": "#c9d6e6", "shadow": "#6f8faf", "onpos": "#0f1622", "pos": "#5fa391", "warn": "#d99a7e", "accent": "#8fb0d0", "surface": "#151f2f", "border": "#304159"},
    "light": {"bg": "linear-gradient(180deg,#87ceeb 0%,#cfe7f5 45%,#e8f2fa 100%)", "ink": "#15263d",
              "muted": "#52677f", "raised": "#ffffff", "line": "#15263d", "shadow": "#15263d", "onpos": "#ffffff", "pos": "#4f7f45", "warn": "#b5603f", "accent": "#6f8faf", "surface": "#f1f6fc", "border": "#b8cfe5"},
}

# Small additions that adapt style.css to Streamlit (kept here so style.css stays exactly your design)
EXTRA = """
.stApp{background:%(bg)s;color:%(ink)s}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:1240px;padding-top:1rem}
.stApp p,.stApp label,.stApp span,.stApp li{color:inherit}
.stMarkdown .finresume-app{min-height:0;background:transparent}
[data-testid="stFileUploader"] section{border:1px dashed %(border)s;border-radius:5px;background:%(surface)s}
[data-testid="stFileUploader"] button{border-radius:4px}
.stButton>button{border-radius:4px;border:1px solid %(border)s;background:%(surface)s;color:%(ink)s}
.stTabs [data-baseweb="tab"]{color:%(muted)s}
.stTabs [aria-selected="true"]{color:%(ink)s}
.fr-gauge{display:block;margin:0 auto}
.fr-gauge .track{stroke:var(--fr-border)} .fr-gauge .arc{stroke:var(--fr-accent)}
.fr-gauge text{fill:var(--fr-ink);font-weight:760}
.fr-gauge .sub{fill:var(--fr-muted);font-weight:500}
.fr-hero-row{display:grid;grid-template-columns:auto 1fr;gap:22px;align-items:center}
.fr-stack>*+*{margin-top:24px}
.fr-fix{padding:10px 0;border-bottom:1px solid var(--fr-border)}
.fr-fix:last-child{border-bottom:0}
.fr-fix b{color:var(--fr-ink)} .fr-fix div{color:var(--fr-muted);font-size:.82rem;margin-top:3px}

.stAppDeployButton,[data-testid="stToolbar"]{display:none}
.block-container{padding-top:1.2rem!important;max-width:1240px!important}
.stApp .finresume-app p{margin:0}
.stApp .finresume-app .fr-eyebrow{font-size:.7rem;margin:0 0 10px}
.stApp .finresume-app .fr-lede{font-size:1rem;margin:14px 0 0}
.stApp .finresume-app .fr-score-note{font-size:.78rem;margin:9px 0 0}
.stApp .finresume-app .fr-skill-label{font-size:.72rem;margin:0 0 9px}
.stApp .finresume-app .fr-build-line{font-size:.82rem;margin:18px 0 0}
.stApp .finresume-app .fr-footnote{font-size:.8rem;margin:16px 0 0}
.stApp .finresume-app .fr-card-title{font-size:.94rem;font-weight:720;margin:0 0 12px}
.stApp .finresume-app .fr-heading{font-size:clamp(2rem,3.6vw,3.2rem);font-weight:760;letter-spacing:-.05em;line-height:1.05;margin:0}
.stApp .finresume-app .fr-score-value{font-size:1.65rem;margin:3px 0 8px}
.stApp .finresume-app .fr-fix div{font-size:.82rem}
.stApp .fr-shell{width:100%%}
.stApp .fr-hero{background:none!important;padding:0!important;margin:0!important}
.stApp .fr-hero::after{display:none}
.stApp .fr-hero-copy{background:%(surface)s;backdrop-filter:none}
[data-testid="stFileUploader"] button{background:%(surface)s!important;color:%(ink)s!important;border:1px solid %(border)s!important}
[data-testid="stFileUploader"] button *,[data-testid="stFileUploader"] small,[data-testid="stFileUploader"] span{color:%(muted)s!important}
.stTabs [data-baseweb="tab"] p{color:%(muted)s!important}
.stTabs [aria-selected="true"] p{color:%(ink)s!important}
[data-testid="stExpander"] details{background:%(surface)s;border-color:%(border)s;border-radius:5px}
[data-testid="stFileUploaderFile"],[data-testid="stFileChip"]{background:%(raised)s!important;border-radius:4px}
[data-testid="stFileUploaderFile"] *,[data-testid="stFileChip"] *{color:%(ink)s!important}
button[role="tab"],button[role="tab"] *{color:%(muted)s!important}
button[role="tab"][aria-selected="true"],button[role="tab"][aria-selected="true"] *{color:%(ink)s!important}
.fr-features{display:flex;gap:18px;flex-wrap:wrap;margin-top:18px;color:var(--fr-muted);font-size:.82rem}
.fr-strip{display:grid;grid-template-columns:auto 1fr;gap:26px;align-items:center}
.stTabs [data-baseweb="tab-list"]{gap:6px;border-bottom:1px solid %(border)s}
.stTabs [data-baseweb="tab"]{padding:8px 14px;border-radius:4px 4px 0 0}
"""


NB = """
/* ---------- NEOBRUTALISM LAYER ---------- */
.stApp .finresume-app .fr-card,.stApp .finresume-app .fr-hero-copy{border:2px solid @line@;border-radius:0;background:@surface@;box-shadow:4px 4px 0 @shadow@}
.stApp .finresume-app .fr-card--flat{box-shadow:3px 3px 0 @shadow@}
.stApp .finresume-app .fr-hero-copy{box-shadow:3px 3px 0 @shadow@}
.stApp .finresume-app .fr-heading{font-weight:900;letter-spacing:-.045em}
.stApp .finresume-app .fr-eyebrow{display:inline-block;padding:3px 8px;border:2px solid @line@;background:@accent@;color:#0f1622;font-weight:900;margin-bottom:14px}
.stApp .finresume-app .fr-card-title{font-weight:900;text-transform:uppercase;letter-spacing:.04em;border-bottom:2px solid @line@;padding-bottom:8px}
.stApp .finresume-app .fr-skill-label{font-weight:900;color:@ink@}
.stApp .finresume-app .fr-pill,.stApp .finresume-app .fr-chip{border:2px solid @line@;border-radius:0;background:@raised@;color:@ink@;font-weight:800;box-shadow:3px 3px 0 @shadow@}
.stApp .finresume-app .fr-pill--positive,.stApp .finresume-app .fr-chip--demonstrated{background:@pos@;color:@onpos@;border-color:@line@}
.stApp .finresume-app .fr-chip--gap{background:@warn@;color:#0f1622;border-color:@line@}
.stApp .finresume-app .fr-progress{height:12px;border:2px solid @line@;background:@raised@;border-radius:0}
.stApp .finresume-app .fr-progress>span{background:@accent@;border-right:2px solid @line@}
.stApp .finresume-app .fr-progress--positive>span{background:@pos@}
.stApp .finresume-app .fr-progress--warning>span{background:@warn@}
.stApp .finresume-app .fr-score-value{font-weight:900}
.stApp .finresume-app .fr-ladder-step{border-bottom:2px solid @line@}
.stApp .finresume-app .fr-ladder-salary{color:@ink@;background:@pos@;color:@onpos@;padding:2px 8px;border:2px solid @line@;font-weight:900}
.stApp .finresume-app .fr-footnote{border:2px solid @line@;border-left-width:6px;background:@raised@;box-shadow:3px 3px 0 @shadow@;color:@ink@;font-weight:600}
.stApp .finresume-app .fr-fix{border-bottom:2px solid @line@}
.stApp .finresume-app .fr-build-line{border-top:2px solid @line@}
.stApp .finresume-app .fr-brand-mark{border:2px solid @line@;border-radius:0;background:@accent@;color:#0f1622;box-shadow:3px 3px 0 @shadow@;font-weight:900}
.stApp .finresume-app .fr-brand{font-weight:900}
.fr-gauge .track{stroke:@raised@} .fr-gauge .arc{stroke:@accent@;stroke-linecap:butt}
.fr-gauge path{stroke-width:14;stroke-linecap:butt}
/* Streamlit widgets */
.stButton>button,[data-testid="stFileUploader"] button{border:2px solid @line@!important;border-radius:0!important;background:@accent@!important;color:#0f1622!important;font-weight:900!important;text-transform:uppercase;letter-spacing:.04em;box-shadow:3px 3px 0 @shadow@;transition:transform 90ms ease,box-shadow 90ms ease}
.stButton>button *,[data-testid="stFileUploader"] button *{color:#0f1622!important}
.stButton>button:hover,[data-testid="stFileUploader"] button:hover{transform:translate(-1px,-1px);box-shadow:4px 4px 0 @shadow@}
.stButton>button:active,[data-testid="stFileUploader"] button:active{transform:translate(3px,3px);box-shadow:0 0 0 @shadow@}
[data-testid="stFileUploader"] section{border:2px dashed @line@!important;border-radius:0!important;box-shadow:4px 4px 0 @shadow@;background:@surface@}
[data-testid="stFileUploaderFile"],[data-testid="stFileChip"]{border:2px solid @line@;border-radius:0!important}
[data-testid="stExpander"] details{border:2px solid @line@!important;border-radius:0!important;box-shadow:3px 3px 0 @shadow@;background:@surface@}
[data-testid="stExpander"] summary{font-weight:800}
textarea,[data-baseweb="textarea"],[data-baseweb="base-input"]{border-radius:0!important}
[data-baseweb="textarea"]{border:2px solid @line@!important;background:@raised@!important}
textarea{color:@ink@!important}
[role="tablist"]{border-bottom:2px solid @line@;gap:10px}
[role="tab"]{border:2px solid @line@;border-bottom:0;border-radius:0;background:@surface@;box-shadow:2px -2px 0 @shadow@;padding:6px 16px}
[role="tab"],[role="tab"] *{color:@ink@!important;font-weight:900;opacity:1!important}
[role="tab"][aria-selected="true"]{background:@accent@}
[role="tab"][aria-selected="true"],[role="tab"][aria-selected="true"] *{color:#0f1622!important}
.react-aria-SelectionIndicator,[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none!important}
/* spacing between sections */
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]{gap:1.8rem}
.stApp .finresume-app .fr-grid{gap:24px}
.stApp .finresume-app .fr-card{padding:24px}
.stApp .finresume-app .fr-grid--scores{margin-bottom:8px!important}
.stApp .finresume-app section[style*="margin-top:16px"]{margin-top:12px!important}
.stApp .finresume-app .fr-footnote{margin:6px 4px 10px}
.stApp .finresume-app .fr-skill-group+.fr-skill-group{margin-top:22px}
.stApp .finresume-app .fr-stack>*+*{margin-top:24px}
.stApp .finresume-app .fr-fix{padding:12px 0}
[role="tablist"]{margin-bottom:12px}
"""


def font_css() -> str:
    """DSEG 7/14-segment fonts (OFL, see assets/fonts/DSEG-LICENSE.txt), embedded so deploys need no CDN."""
    import base64
    out = ""
    for fam, stem in (("DSEG7", "DSEG7Classic"), ("DSEG14", "DSEG14Classic")):
        for weight, suffix in ((400, "Regular"), (700, "Bold")):
            p = ROOT / "assets" / "fonts" / f"{stem}-{suffix}.woff2"
            if p.exists():
                b64 = base64.b64encode(p.read_bytes()).decode("ascii")
                out += (f"@font-face{{font-family:'{fam}';font-weight:{weight};font-style:normal;font-display:swap;"
                        f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    return out


FONTS = """
/* ---------- LAYOUT: use the full width ---------- */
[data-testid="stMainBlockContainer"],.block-container{max-width:100%!important;padding-left:1.5rem!important;padding-right:1.5rem!important}
/* ---------- DSEG TYPOGRAPHY ---------- */
.stApp .finresume-app .fr-brand,.stApp .finresume-app .fr-eyebrow,.stApp .finresume-app .fr-card-title,
.stApp .finresume-app .fr-skill-label,.stApp .finresume-app .fr-pill,.stApp .finresume-app .fr-ladder-year,
.stApp .finresume-app .fr-ladder-salary,.stApp .finresume-app .fr-features,.stApp .finresume-app .fr-brand-mark,
.stApp .finresume-app .fr-version,.stButton>button,[data-testid="stFileUploader"] button,[role="tab"],[role="tab"] *{
  font-family:'DSEG14','Inter',monospace!important;font-weight:700;letter-spacing:.06em;font-synthesis:none}
.stApp .finresume-app .fr-heading{font-family:'DSEG14','Inter',monospace;font-weight:700;font-synthesis:none;
  font-size:clamp(1.5rem,2.6vw,2.3rem);letter-spacing:.02em;line-height:1.25}
.stApp .finresume-app .fr-score-value{font-family:'DSEG7','Inter',monospace;font-weight:700;font-synthesis:none;letter-spacing:.04em;font-size:2rem}
.stApp .finresume-app .fr-score-value .fr-score-note{font-family:'Inter',sans-serif;font-size:.8rem;letter-spacing:0;margin:0 0 0 6px}
.fr-gauge text{font-family:'DSEG7','Inter',monospace;font-weight:700}
.fr-gauge .sub{font-family:'Inter',sans-serif;font-weight:500}
.stApp .finresume-app .fr-pill{font-size:.68rem;margin:0 10px 10px 0}
.stApp .finresume-app .fr-pill--positive{font-family:'Inter',sans-serif!important;letter-spacing:0;font-size:.76rem;font-weight:800}
.stApp .finresume-app .fr-brand,.stApp .finresume-app .fr-eyebrow,.stApp .finresume-app .fr-card-title,.stApp .finresume-app .fr-skill-label,
.stApp .finresume-app .fr-features,.stApp .finresume-app .fr-ladder-year,.stApp .finresume-app .fr-ladder-salary,.stApp .finresume-app .fr-pill,
[role="tab"],.stButton>button,[data-testid="stFileUploader"] button{word-spacing:.45em}
.stApp .finresume-app .fr-heading{word-spacing:.4em;letter-spacing:.06em}
.stApp .finresume-app .fr-brand{letter-spacing:.12em}
.stApp .finresume-app .fr-version{letter-spacing:.2em;font-size:.6rem}
.stApp .finresume-app .fr-ladder-salary{font-size:.72rem}
.stApp .finresume-app .fr-ladder-year{font-size:.68rem}
.stApp .finresume-app .fr-card-title{font-size:.88rem}
.stApp .finresume-app .fr-skill-label{font-size:.66rem}
"""


def nb_css(theme: str) -> str:
    out = NB
    for k, v in PAGE[theme].items():
        out = out.replace(f"@{k}@", v)
    return out



def flat(s: str) -> str:
    """Streamlit's markdown turns indented / blank-line HTML into code blocks, so flatten it."""
    return "".join(line.strip() for line in s.splitlines())


def block(theme: str, inner: str) -> None:
    st.markdown(flat(f'<div class="finresume-app" data-theme="{theme}"><div class="fr-shell">{inner}</div></div>'),
                unsafe_allow_html=True)


def tone(v):
    return "positive" if v >= 70 else "warning" if v < 50 else ""


def chips(items, variant=""):
    cls = f" fr-chip--{variant}" if variant else ""
    return "".join(f'<span class="fr-chip{cls}">{E(str(i))}</span>' for i in items) or '<span class="fr-score-note">none detected</span>'


def gauge(score):
    pct = 0 if score is None else max(0, min(100, score))
    c = 3.14159 * 70  # half circle length (r=70)
    label = "--" if score is None else str(score)
    return (f'<svg class="fr-gauge" width="190" height="125" viewBox="0 0 190 125" role="img" aria-label="Overall score {label} of 100">'
            f'<path class="track" d="M25 100 A70 70 0 0 1 165 100" fill="none" stroke-width="18" stroke-linecap="butt"/>'
            f'<path class="arc" d="M25 100 A70 70 0 0 1 165 100" fill="none" stroke-width="18" stroke-linecap="butt" '
            f'stroke-dasharray="{c * pct / 100:.1f} {c:.1f}"/>'
            f'<text x="95" y="88" font-size="34" text-anchor="middle">{label}</text>'
            f'<text class="sub" x="95" y="110" font-size="13" text-anchor="middle">/100</text></svg>')


def hero_copy(theme):
    block(theme, '<section class="fr-hero" style="padding-block:6px 0;margin:0"><div class="fr-hero-copy" style="max-width:none">'
                 '<p class="fr-eyebrow">&mdash; Resume analyzer, no LLM &mdash;</p>'
                 '<div class="fr-heading">Your <span style="color:var(--fr-positive)">FinTech</span> Career, One Analysis Away.</div>'
                 '<p class="fr-lede">Get instant insights, improve your resume, and unlock better opportunities.</p>'
                 '<div class="fr-features"><span>&#9889; Instant analysis</span><span>&#128737; FinTech focused</span>'
                 '<span>&#128200; Actionable insights</span></div></div></section>')


def overall(theme, r):
    if r:
        pk = r["package"]
        body = (f'<div class="fr-card-title" style="font-size:1.3rem">{E(r["rating"])}</div>'
                f'<p class="fr-lede" style="margin-top:6px"><span class="fr-pill fr-pill--positive">{E(r["track_name"])}</span> '
                f'<span class="fr-pill">{pk["low"]} - {pk["high"]} LPA</span> '
                f'<span class="fr-pill">confidence: {E(str(pk["confidence"]))}</span></p>'
                f'<p class="fr-score-note">ML cross-check (synthetic data): {E(r["ml"]["label"])} ({r["ml"]["confidence"]:.0%})</p>')
        g = gauge(r["overall"])
    else:
        body = ('<div class="fr-card-title" style="font-size:1.15rem">Upload your resume to get started</div>'
                '<p class="fr-score-note" style="font-size:.9rem">Discover your strengths, find skill gaps, and see how you stand in the FinTech industry.</p>')
        g = gauge(None)
    block(theme, f'<section class="fr-card" style="margin:6px 0 16px"><div class="fr-strip"><div>{g}</div><div>{body}</div></div></section>')


def scores(theme, r):
    items = list(r["subscores"].items()) if r else [(n, None) for n in
             ("ATS Hygiene", "Technical Depth", "FinTech Relevance", "Action Verbs & Quantification")]
    cards = ""
    for n, v in items:
        show = "--" if v is None else v
        cls = "" if v is None or not tone(v) else f" fr-progress--{tone(v)}"
        width = 0 if v is None else max(0, min(100, int(v)))
        cards += (f'<article class="fr-card fr-card--flat"><div class="fr-skill-label">{E(n)}</div>'
                  f'<div class="fr-score-value">{show}<span class="fr-score-note">/100</span></div>'
                  f'<div class="fr-progress{cls}"><span style="--fr-progress:{width}%"></span></div></article>')
    block(theme, f'<section class="fr-grid fr-grid--scores" style="margin-bottom:16px">{cards}</section>')


def workspace(theme, r):
    ev = r["evidence"]
    by = {k: [s + ("*" if s in DOMAINS[r["track"]] else "") for s, e in ev.items() if e == k]
          for k in ("demonstrated", "listed", "learning")}
    gaps = [f'{g["skill"]} [{g["status"]}]' for g in r["gaps"]]
    left = (f'<article class="fr-card"><div class="fr-card-title">Skill evidence</div>'
            f'<div class="fr-skill-group"><p class="fr-skill-label">Demonstrated</p><div class="fr-chip-list">{chips(by["demonstrated"], "demonstrated")}</div></div>'
            f'<div class="fr-skill-group"><p class="fr-skill-label">Listed</p><div class="fr-chip-list">{chips(by["listed"])}</div></div>'
            f'<div class="fr-skill-group"><p class="fr-skill-label">Learning</p><div class="fr-chip-list">{chips(by["learning"])}</div></div>'
            f'<div class="fr-skill-group"><p class="fr-skill-label">Gaps for {E(r["track_name"])}</p><div class="fr-chip-list">{chips(gaps, "gap")}</div></div>'
            f'<p class="fr-build-line">* counts toward your best-fit track</p></article>')
    ladder = "".join(f'<div class="fr-ladder-step"><span class="fr-ladder-year">{E(w)}</span>'
                     f'<span class="fr-ladder-role">{E(role)}</span><span class="fr-ladder-salary">{E(pk)}</span></div>'
                     for w, role, pk in r["path"])
    p = r["package"]
    right = (f'<article class="fr-card"><div class="fr-card-title">Career path</div><div class="fr-ladder">{ladder}</div>'
             f'<p class="fr-footnote">{E(p["note"])}</p></article>')
    block(theme, f'<section class="fr-grid fr-grid--workspace">{left}{right}</section>')


def guidance(theme, r):
    fixes = "".join(f'<div class="fr-fix"><b>[{E(p["category"])}]</b> {E(p["issue"])}<div>&rarr; {E(p["fix"])}</div></div>'
                    for p in r["problems"]) or '<p class="fr-score-note">Nothing major found.</p>'
    build = "".join(f'<div class="fr-fix">{E(x)}</div>' for x in r["projects"])
    b = r["bridge"]
    steps = "".join(f'<div class="fr-fix">{i}. {E(x)}</div>' for i, x in enumerate(b["steps"], 1))
    have = f'<p class="fr-score-note">You already show: {E(", ".join(b["have"]))}</p>' if b["have"] else ""
    block(theme,
          f'<section class="fr-grid fr-grid--workspace" style="margin-top:16px">'
          f'<article class="fr-card"><div class="fr-card-title">What\'s wrong &rarr; how to fix</div>{fixes}</article>'
          f'<div class="fr-stack"><article class="fr-card"><div class="fr-card-title">Build this</div>{build}'
          f'<p class="fr-build-line"><b>Certifications (verify names):</b> {E("; ".join(r["certs"]))}</p></article>'
          f'<article class="fr-card"><div class="fr-card-title">Second option: {E(b["track_name"])}</div>{have}{steps}</article></div>'
          f'</section>')


def main():
    st.set_page_config(page_title="FINRESUME", page_icon="📄", layout="wide")
    st.session_state.setdefault("theme", "dark")
    theme = st.session_state["theme"]
    st.markdown(f"<style>{font_css()}{CSS}{EXTRA % PAGE[theme]}{nb_css(theme)}{FONTS}</style>", unsafe_allow_html=True)

    c1, c3 = st.columns([8, 1.3])
    c1.markdown(flat('<div class="finresume-app" data-theme="%s"><span class="fr-brand"><span class="fr-brand-mark">F</span>'
                     'FINRESUME <span class="fr-version">v1.0</span></span></div>' % theme), unsafe_allow_html=True)
    if c3.button("☀ Light" if theme == "dark" else "☾ Night", use_container_width=True):
        st.session_state["theme"] = "light" if theme == "dark" else "dark"
        st.rerun()

    tab_home, tab_rules = st.tabs(["Home", "Rules"])

    with tab_home:
        left, right = st.columns([1.15, 1], gap="large")
        with left:
            hero_copy(theme)
        with right:
            up = st.file_uploader("Upload your resume (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"])
            with st.expander("...or paste resume text"):
                pasted = st.text_area("Resume text", height=150, label_visibility="collapsed")
        text = extract_text(up.read(), up.name) if up else pasted
        r = analyze(text) if text and text.strip() else None

        overall(theme, r)
        scores(theme, r)
        if not r:
            block(theme, '<p class="fr-footnote">Tip: use clear section headings (Education, Skills, Projects, Experience) '
                         'and start bullets with action verbs and numbers.</p>')
        else:
            if r["cap_note"]:
                block(theme, f'<p class="fr-footnote">{E(r["cap_note"])}</p>')
            workspace(theme, r)
            guidance(theme, r)
            for n in r["notes"]:
                block(theme, f'<p class="fr-footnote">{E(n)}</p>')
            for w in r["warnings"]:
                block(theme, f'<p class="fr-footnote" style="border-left-color:var(--fr-warning)">Check: {E(w)}</p>')
            with st.expander("Detection details"):
                st.write("Sections: " + ", ".join(r["sections_found"]))
                st.write("Projects: " + (" | ".join(r["project_titles"]) or "none"))
                st.write("Package inputs: " + ", ".join(f"{k}: {v}" for k, v in r["package"]["inputs"].items()))

    with tab_rules:
        st.markdown("**Sub-scores:** ATS Hygiene, Technical Depth, FinTech Relevance, Quantified Impact. "
                    "The overall score is a transparent rubric, capped at 65 when FinTech relevance is below 35. "
                    "The ML model is only a cross-check trained on synthetic data. Package ranges are estimates.")


if __name__ == "__main__":
    main()
