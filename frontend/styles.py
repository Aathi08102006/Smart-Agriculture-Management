"""Shared, offline-safe design system for AgriSmart."""
from base64 import b64encode
from html import escape
from pathlib import Path
import streamlit as st

CSS = """<style>
:root {--ink:#1c3327;--muted:#63756a;--green:#236a47;--line:#dfe7dc;--surface:#fff;--canvas:#f3f5ef}
.stApp{background:var(--canvas);color:var(--ink);font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
[data-testid="stHeader"]{background:#f3f5ef;border-bottom:1px solid #e2e8de}
[data-testid="stAppDeployButton"]{display:none}
.block-container{max-width:1460px;padding:4.5rem 2rem 2.5rem}
/* Keep the sidebar on its own dark surface. Streamlit uses these same
   wrapper test IDs throughout the application, including the sidebar. */
[data-testid="stSidebar"]{background:#112f25!important;border-right:1px solid #214c38}
[data-testid="stSidebarContent"],
[data-testid="stSidebarUserContent"],
[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stSidebar"] [data-testid="stVerticalBlockBorderWrapper"]>div,
[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{
 background:transparent!important;border:0!important;box-shadow:none!important;border-radius:0!important
}
[data-testid="stSidebar"] [data-testid="stSidebarHeader"] button{color:#edf7ef!important}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,[data-testid="stSidebar"] small{color:#e6f0e8!important}
[data-testid="stSidebar"] [data-testid="stRadio"] [role="radiogroup"]{gap:3px;width:100%}
[data-testid="stSidebar"] [data-testid="stRadio"] label{display:flex;width:100%;box-sizing:border-box;padding:9px 11px;margin:1px 0;border-radius:9px;min-height:42px;background:transparent}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:#224c37}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked){background:#315f45;box-shadow:inset 3px 0 #c1df91}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p{font-weight:750;color:#fff!important}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#c1d4c5!important}
[data-testid="stSidebar"] button{background:#2d5e43;color:#fff!important;border:1px solid #76977e}
[data-testid="stSidebar"] [data-testid="stExpander"] details{background:#183d2e;border-color:#45634f;color:#e6f0e8}
[data-testid="stSidebar"] [data-testid="stExpander"] summary{color:#e6f0e8!important}
[data-testid="stSidebar"] [data-testid="stExpander"] summary svg{fill:#e6f0e8}
[data-testid="stSidebar"] [data-testid="stAlert"] p{color:#664216!important}
[data-testid="stSidebar"] hr{border-color:#3a6149}
.brand{display:flex;align-items:center;gap:11px;padding:4px 0 21px;color:white}
.brandmark{width:43px;height:43px;border-radius:13px;background:#cce7a7;color:#153d29;display:grid;place-items:center;font-size:23px;font-weight:900}
.brand strong{color:#ffffff!important;font-size:23px;line-height:1;letter-spacing:-1px;display:block}
.brand small{display:block;margin-top:6px;font-size:12px;color:#afcdb7!important}
.ag-heading{display:flex;align-items:end;justify-content:space-between;margin:0 0 12px}
.ag-heading h1{font-size:clamp(1.75rem,3.2vw,2.5rem);font-weight:800;line-height:1.12;letter-spacing:-1.4px;padding:0;margin:0 0 8px;color:var(--ink)}
.ag-heading p{font-size:.95rem;line-height:1.55;color:var(--muted);margin:0}
.farm-banner{min-height:198px;border-radius:18px;padding:25px 28px;display:flex;align-items:center;position:relative;overflow:hidden;background:linear-gradient(110deg,#163d2c 0%,#236849 100%);margin-bottom:8px}
.farm-banner-copy{position:relative;z-index:1;max-width:56%;min-width:0}
.farm-banner h1{color:#fff;font-size:clamp(1.8rem,3.2vw,3rem);letter-spacing:-1.6px;line-height:1.08;padding:0;margin:8px 0 12px;font-weight:800}
.farm-banner p{color:#e0eadb;margin:0;line-height:1.6;font-size:1rem}
.hero-meta{display:inline-flex;align-items:center;gap:7px;color:#e0eccb;font-size:12px;font-weight:650}
.hero-meta::before{content:"";display:block;background:#c8e69d;height:7px;width:7px;border-radius:100%}
.kpi-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:5px 0 6px}
.kpi-grid.two{grid-template-columns:repeat(2,minmax(0,1fr))}
.kpi-grid.three{grid-template-columns:repeat(3,minmax(0,1fr))}
.kpi{border:1px solid var(--line);background:var(--surface);border-radius:16px;padding:16px 17px;min-height:118px;box-shadow:0 3px 9px #193d2410;display:flex;flex-direction:column;gap:8px;min-width:0}
.kpi-top{display:flex;align-items:center;justify-content:space-between;gap:6px}
.kpi-label{font-size:13px;font-weight:650;color:#5c7063}
.kpi-icon{flex:none;width:35px;height:35px;display:grid;place-items:center;background:#e7f1df;color:#236447;font-size:18px;font-weight:700;border-radius:10px}
.kpi-icon.gold{background:#f7edcf;color:#87601f}.kpi-icon.blue{background:#e1eef3;color:#245d70}
.kpi-value{font-size:clamp(1.25rem,2.2vw,1.8rem);line-height:1.18;font-weight:800;color:#203f2b;letter-spacing:-.7px;overflow-wrap:anywhere}
.kpi-meta{font-size:11.5px;color:#65766b;line-height:1.4}
.kpi.negative .kpi-value{color:#a14434}
/* Only style explicitly bordered content containers, never the generic
   wrapper or sidebar shell. Native Streamlit containers handle their own border. */
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlockBorderWrapper"]>div[style*="border"]{border-radius:14px}
[data-testid="stForm"]{border:1px solid var(--line);background:#fff;border-radius:17px;padding:24px}
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);padding:16px;border-radius:15px}
.stButton button,.stFormSubmitButton button,.stDownloadButton button{font-weight:650;border-radius:10px;min-height:44px;transition:background .15s ease,border-color .15s ease}
.stButton button:hover,.stFormSubmitButton button:hover,.stDownloadButton button:hover{border-color:#4f8b5f}
.stTabs [data-baseweb="tab-list"]{background:#fff;border-radius:12px;border:1px solid var(--line);padding:5px 8px;gap:8px;margin-bottom:10px}
.stTabs [data-baseweb="tab"]{height:42px;border-radius:7px;font-weight:650;padding:0 14px}
.stTabs [aria-selected="true"]{background:#e6f0e1;color:#236447}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stTextArea"] textarea{border-radius:8px}
.task{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:14px 0;border-bottom:1px solid #e7ece4}
.task:last-child{border-bottom:0}
.task-left{display:flex;align-items:center;gap:11px;min-width:0}
.task-icon{flex:none;width:36px;height:36px;display:grid;place-items:center;border-radius:11px;font-size:17px;background:#e5efdc;color:#306348}
.task-icon.water{background:#e2eff4;color:#1b6983}
.task strong{font-size:14px;color:#263f31;display:block;overflow-wrap:anywhere}
.task small{font-size:12px;color:#6b7d71}
.task-tag{background:#e8efd9;padding:6px 10px;border-radius:30px;color:#42632b;white-space:nowrap;font-size:11px;font-weight:650}
.task-tag.overdue{background:#fae5dd;color:#9a3c26}
.crop-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:10px}
.crop-card{background:#fff;border:1px solid #dfe8dc;padding:16px;border-radius:14px;min-width:0}
.crop-card h4{font-size:1rem;font-weight:750;color:#244434;margin:7px 0;padding:0;overflow-wrap:anywhere}
.crop-card p{font-size:12px;color:#697c6d;margin:5px 0;overflow-wrap:anywhere}
.crop-card .crop-area{font-size:20px;font-weight:800;color:#285d3a;margin:10px 0 2px}
.crop-card .crop-date{font-size:11px;color:#607164}
.crop-pill{display:inline-block;padding:5px 10px;border-radius:20px;background:#e8eddf;color:#4f6246;font-size:11px;font-weight:700}
.crop-pill.growing{background:#dcf1dc;color:#246239}.crop-pill.ready{background:#f7edcf;color:#815d16}.crop-pill.harvested{background:#e1e9e7;color:#52635d}
@media(max-width:1050px){.block-container{padding:4.25rem 1.4rem 2rem}.kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.crop-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:620px){.block-container{padding:4rem .9rem 1.5rem}.farm-banner{padding:23px;min-height:210px}.farm-banner-copy{max-width:100%}.farm-banner::before{content:"";position:absolute;inset:0;background:rgba(21,59,43,.55)}.kpi-grid,.kpi-grid.three,.kpi-grid.two{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px}.kpi{padding:12px;min-height:119px}.kpi-icon{width:28px;height:28px;font-size:15px}.kpi-label{font-size:12px}.crop-grid{grid-template-columns:1fr}.task-tag{white-space:normal;text-align:right}}
</style>"""

def apply_styles():
    st.markdown(CSS, unsafe_allow_html=True)

def brand():
    st.markdown('<div class="brand"><div class="brandmark">✳</div><div><strong>AgriSmart</strong><small>Farm workspace</small></div></div>',unsafe_allow_html=True)

def heading(title,subtitle):
    st.markdown(f'<div class="ag-heading"><div><h1>{escape(title)}</h1><p>{escape(subtitle)}</p></div></div>',unsafe_allow_html=True)

def banner(today):
    path=Path(__file__).with_name("assets") / "farm-hero.jpg"
    style=""
    if path.is_file():
        encoded=b64encode(path.read_bytes()).decode("ascii")
        style=' style="background-image:linear-gradient(90deg,#153b2b 0%,rgba(21,59,43,.98) 30%,rgba(21,59,43,.78) 48%,rgba(21,59,43,.05) 100%),url(data:image/jpeg;base64,'+encoded+');background-size:cover;background-position:center right"'
    st.markdown(f'<div class="farm-banner"{style}><div class="farm-banner-copy"><div class="hero-meta">{escape(today)}</div><h1>Farm overview</h1><p>Monitor field activity, crop progress and recorded farm finances in one place.</p></div></div>',unsafe_allow_html=True)

def kpi_grid(items):
    """Each card is (label, value, detail, symbol, accent, negative)."""
    size={2:"two",3:"three"}.get(len(items),"")
    cards=[]
    for label,value,detail,symbol,accent,negative in items:
        cls="kpi negative" if negative else "kpi"
        accent=accent if accent in ("gold","blue") else ""
        cards.append(f'<div class="{cls}"><div class="kpi-top"><div class="kpi-label">{escape(label)}</div><span class="kpi-icon {accent}" aria-hidden="true">{escape(symbol)}</span></div><div class="kpi-value">{escape(str(value))}</div><div class="kpi-meta">{escape(detail)}</div></div>')
    st.markdown(f'<div class="kpi-grid {size}">{"".join(cards)}</div>',unsafe_allow_html=True)

def task(row,today):
    due=row["due_date"]
    cls="task-tag overdue" if due<today else "task-tag"
    label="Overdue" if due<today else ("Today" if due==today else due)
    icon="◈" if row["kind"]=="Fertilizer" else "≈"
    icon_cls="task-icon water" if row["kind"]=="Irrigation" else "task-icon"
    st.markdown(f'<div class="task"><div class="task-left"><span class="{icon_cls}" aria-hidden="true">{icon}</span><div><strong>{escape(row["kind"])} · {escape(row["crop_name"])}</strong><small>{escape(row["plot"])} · {escape(due)}</small></div></div><span class="{cls}">{escape(label)}</span></div>',unsafe_allow_html=True)

def crop_cards(rows):
    cards=[]
    for r in rows:
        cls={"Growing":"growing","Ready":"ready","Harvested":"harvested"}.get(r["status"],"")
        cards.append(f'<div class="crop-card"><span class="crop-pill {cls}">{escape(r["status"])}</span><h4>{escape(r["name"])}</h4><p>{escape(r["plot"])}</p><div class="crop-area">{r["area"]:g} acres</div><p class="crop-date">Expected harvest · {escape(r["expected_harvest"])}</p></div>')
    st.markdown(f'<div class="crop-grid">{"".join(cards)}</div>',unsafe_allow_html=True)
