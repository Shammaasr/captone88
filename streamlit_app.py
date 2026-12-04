"""Capstone II | Comparative Analysis of Large Language Models.

Interactive presentation of the team's *recorded* cross-model article evaluations.
It does not judge article accuracy independently or infer factual correctness.
"""

from __future__ import annotations

import html
import io
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


# ---------------------------- APP & DESIGN ----------------------------
st.set_page_config(
    page_title="Capstone II | Comparative Analysis of LLMs",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#14283F"
INK = "#172B46"
BLUE = "#316EB5"
TEAL = "#17A5A0"
SKY = "#77BEDA"
PALE = "#E9F2FB"
FAINT = "#F5F8FC"
MUTED = "#64758B"
GRID = "#E9EFF6"
SEVERE = "#25528A"
MILD = "#2AB2AA"

MODELS = ["ChatGPT", "Copilot", "Gemini", "Claude", "DeepSeek"]
FIELDS = ["Chemistry", "Philosophy", "Mathematics & Physics", "Medical Studies", "Psychology"]
FIELD_MAPPING = {"Medicine": "Medical Studies"}
EXPERIMENT_NAMES = {1: "Experiment 1", 2: "Experiment 2"}
NAV = ["Overview", "Experiment 1", "Experiment 2", "Model Comparison", "Hallucination Analysis", "Article Explorer"]
REQUIRED = {"experiment", "academic_field", "article_id", "subject_origin", "evaluator", "severe_flags", "mild_flags"}

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root { --navy:#14283F; --ink:#172B46; --muted:#64758B; --line:#E5ECF5; }
* { font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
html, body, .stApp { background: #F3F7FC; }
/* Keep Streamlit header controls available so a collapsed sidebar can be reopened. */
[data-testid="stHeader"] {
    background: transparent !important;
    height: 3.25rem !important;
    min-height: 3.25rem !important;
    z-index: 999 !important;
}
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"],
[data-testid="stSidebarCollapseButton"] {
    visibility: visible !important;
    opacity: 1 !important;
}

[data-testid="stMain"] { background: #F3F7FC; }
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 1680px; padding: 0 2rem 3rem 2rem !important;
}
[data-testid="stSidebar"] {
    background:#10243B !important; width: 286px !important;
    min-width: 286px !important; min-height:100vh !important;
    border-right: 1px solid #1C3B60;
}
[data-testid="stSidebar"] > div:first-child {
    background:#10243B !important; min-height:100vh !important;
}
[data-testid="stSidebarUserContent"] { padding: 19px 15px 32px !important; }
[data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] p, [data-testid="stSidebar"] small,
[data-testid="stSidebar"] h2 { color:#DDE8F4; }
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] { gap:.28rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    margin:0!important; padding: 12px 13px!important; border-radius:10px!important;
    color:#C3D3E5!important; transition:background .16s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:#203A58 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background:#26517C!important; border-left:3px solid #79C8E6;
    padding-left:10px!important; box-shadow: 0 2px 10px rgba(0,0,0,.13);
}
[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    font-size: .90rem !important; font-weight:600!important; color:#E6F0FA!important;
}
/* Do not hide radio-label child elements: Streamlit's DOM can change between versions. */
[data-testid="stSidebar"] [data-testid="stExpander"] {border:1px solid #30506D!important; border-radius:10px!important;}
[data-testid="stSidebar"] [data-testid="stExpander"] summary {color:#C7DBEB!important;}
[data-testid="stSidebar"] [data-testid="stFileUploader"] {background:#EAF0F7;border-radius:8px;}
[data-testid="stSidebar"] [data-testid="stFileUploader"] * {color:#243B54!important;}
[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {border:1px solid #6C8DAE!important; color:#152E49!important;}
[data-testid="stMetric"] {
    background:#FFF; border:1px solid #E5ECF5; border-radius:13px; padding:17px 20px;
    box-shadow:0 5px 22px rgba(18,41,74,.035);
}
[data-testid="stMetricLabel"] p {color:#6A7B91!important; font-size:.83rem!important; font-weight:600!important;}
[data-testid="stMetricValue"] div {color:#14283F!important; font-weight:800!important; font-size:1.8rem!important;}
[data-testid="stVerticalBlock"] > div {min-width:0;}
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    border:1px solid #DDE8F1!important; border-radius:9px!important; background:#FFF!important;
}
[data-testid="stDataFrame"] {border-radius:12px; overflow:hidden;}
[data-testid="stTabs"] [data-baseweb="tab-list"] {gap:8px;}
[data-testid="stTabs"] button[role="tab"] {border-radius:10px 10px 0 0; font-weight:700;}
[data-testid="stPlotlyChart"] {background:#FFF; border-radius:11px;}
hr {border-color:#E0E8F1!important;}
.brand {
    display:flex;align-items:center;gap:12px;margin:8px 0 36px;padding:2px 5px;
}
.brand-mark {width:43px;height:43px;border-radius:12px;background:linear-gradient(135deg,#346FAE,#2DB9BA);
    display:grid;place-items:center;color:#FFF;font-size:22px; font-weight:800;box-shadow:0 7px 17px #07192c50;}
.brand-text {color:#FFF;font-weight:800;letter-spacing:-.45px;font-size:1.07rem;line-height:1.28;}
.brand-sub {color:#97B9D3;font-size:.70rem;letter-spacing:1.4px;font-weight:700;margin-top:4px;}
.nav-head {font-size:.68rem;color:#82A6C1!important;letter-spacing:2px;font-weight:800;margin:0 0 11px 11px;}
.sidebar-note {margin-top:30px;padding:18px 14px;border:1px solid #2F4C6D;border-radius:12px;
    background:rgba(255,255,255,.045);}
.sidebar-note .micro {font-size:.70rem;color:#9FC5D9;letter-spacing:1.35px;font-weight:800;}
.sidebar-note .big {font-size:.90rem;color:#E6F0FC;font-weight:700;line-height:1.6;margin-top:8px;}
.sidebar-note .sub {font-size:.76rem;line-height:1.6;color:#AFC1D2;margin-top:7px;}
.hero {background:linear-gradient(120deg,#132843 0%,#1D446D 66%,#217E95 133%);
    min-height:190px;padding:32px 38px 31px;border-radius:0 0 19px 19px;
    margin:0 0 26px;position:relative;overflow:hidden;color:#FFF;}
.hero:after {content:"";display:block;width:350px;height:350px;border-radius:50%;
    border:1px solid rgba(255,255,255,.11);position:absolute;top:-200px;right:-65px;
    box-shadow:0 0 0 53px rgba(255,255,255,.035),0 0 0 108px rgba(255,255,255,.018);}
.hero-kicker {font-size:.71rem;letter-spacing:2.2px;color:#A7D2E7;font-weight:800;text-transform:uppercase;}
.hero h1 {font-size:clamp(1.5rem, 2.4vw, 2.55rem);font-weight:800;line-height:1.13;
    letter-spacing:-1.2px;max-width:920px;margin:12px 0 11px;color:#FFF;position:relative;z-index:1;}
.hero p {font-size:.98rem;line-height:1.6;color:#D8EAF6;max-width:950px;margin:0;position:relative;z-index:1;}
.hero-chips {display:flex;gap:8px;flex-wrap:wrap;margin-top:16px;position:relative;z-index:1;}
.hero-chip {border:1px solid rgba(185,224,249,.25);background:rgba(255,255,255,.09);
    padding:6px 11px;border-radius:99px;font-size:.73rem;color:#E8F4FA;font-weight:700;}
.section-row {display:flex;justify-content:space-between;align-items:baseline;gap:15px;
    margin-top:18px;margin-bottom:11px;}
.section-title {font-size:1.25rem;color:#14283F;font-weight:800;letter-spacing:-.35px;}
.section-sub {font-size:.85rem;color:#7A8CA0;line-height:1.6;}
.chart-shell {background:#FFF;border:1px solid #E5ECF5;border-radius:15px;
    padding:17px 20px 10px;box-shadow:0 5px 20px rgba(26,45,76,.035);}
.chart-head {font-weight:800;font-size:.99rem;color:#1A3553;margin-bottom:3px;}
.chart-desc {font-size:.77rem;color:#7A8B9C;margin-bottom:8px;}
.insight {background:#FFF;border:1px solid #E1EAF3;border-radius:15px;padding:18px 21px;
    box-shadow:0 4px 19px rgba(19,50,87,.035);min-height:150px;}
.insight .eyebrow {font-size:.68rem;color:#268EAA;font-weight:800;text-transform:uppercase;letter-spacing:1.35px;}
.insight h3 {font-size:1.09rem;color:#173553;font-weight:800;margin:9px 0 7px;line-height:1.34;}
.insight p {font-size:.84rem;color:#61758A;line-height:1.6;margin:0;}
.study-text {background:#FFF;border:1px solid #E5ECF5;border-radius:15px;padding:24px 27px;
    color:#476079;font-size:.94rem;line-height:1.9;}
.study-text strong {color:#183C5C;}
.method-flow {display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:9px;}
.method-step {background:#FFF;border:1px solid #E5ECF5;border-radius:13px;padding:17px 16px;}
.method-step .no {font-size:.68rem;color:#2896AF;font-weight:800;letter-spacing:1px;}
.method-step strong {display:block;font-size:.85rem;color:#1B3857;margin-top:8px;}
.method-step span {font-size:.77rem;color:#7A899A;line-height:1.5;display:block;margin-top:5px;}
.def-row {background:#FFF;border:1px solid #E6ECF5;padding:15px 18px;border-radius:12px;min-height:105px;}
.def-row .def-title {font-weight:800;color:#1D4666;font-size:.86rem;}
.def-row p {font-size:.78rem;line-height:1.55;color:#6C8093;margin:7px 0 0;}
.smallprint {font-size:.78rem;color:#77899C;line-height:1.65;margin:9px 0;}
.count-band {margin:11px 0 9px;padding:14px 19px;border-radius:12px;background:#E8F1FA;
    border-left:4px solid #3D80BE;color:#335B7B;font-size:.86rem;line-height:1.65;}
.finding-block {background:#FFF;border-radius:14px;padding:18px 21px;border:1px solid #E5ECF5;margin-bottom:12px;}
.finding-block .big {font-size:1.36rem;font-weight:800;color:#173E65;}
.finding-block .label {font-size:.77rem;color:#607A91;margin-top:4px;line-height:1.6;}
@media(max-width:900px) {
    [data-testid="stMainBlockContainer"],.block-container {padding: 0 .8rem 2rem .8rem!important;}
    .hero {padding:28px 21px;border-radius:0 0 15px 15px;}
    .method-flow {grid-template-columns:1fr 1fr;}
}

/* Final presentation refinements */
.article-banner {display:flex;gap:13px;align-items:center;flex-wrap:wrap;background:#E5F1FA;
    border-left:4px solid #208EAE;color:#2B597A;padding:13px 19px;margin-top:20px;border-radius:10px;}
.article-banner span {font-size:.82rem;font-weight:680;}
.article-banner strong {color:#164E79;font-size:.93rem;font-weight:850;}
[data-testid="stAppViewContainer"] {background:#F1F6FC!important;}
[data-testid="stMainBlockContainer"], .block-container {padding:0 2.2rem 4rem 2.2rem!important;}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#102844 0%,#102A47 60%,#0D2037 100%)!important;}
[data-testid="stSidebar"] > div:first-child {background:transparent!important;}
[data-testid="stSidebarUserContent"] {padding:29px 14px 24px!important;}
.brand {margin:3px 6px 44px 6px;gap:14px;}
.brand-mark {background:linear-gradient(135deg,#2B7BC1,#1BB1B8);border-radius:11px;
    font-size:15px;letter-spacing:-1px;width:45px;height:45px;box-shadow:none;}
.brand-text {font-size:1.09rem;line-height:1.28;}
.brand-sub {color:#82A5C4;letter-spacing:1.3px;font-size:.59rem;}
.nav-head {font-size:.63rem;color:#8AAECF!important;margin:0 0 12px 16px;}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] {gap:7px;}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding:13px 17px!important;border-radius:8px!important; border:1px solid transparent!important;
    transition:background .15s ease,border .15s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {background:#203F60!important;}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background:#24547C!important;border:1px solid #3B759A!important;border-left:3px solid #49BAD0!important;
    padding-left:15px!important;box-shadow:none!important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    font-size:.92rem!important;letter-spacing:.05px;font-weight:650!important;
}
.nav-footer {border-top:1px solid #2B4969;padding:18px 13px;color:#819FB9;font-size:.66rem;
    font-weight:750;letter-spacing:1.5px;margin-top:42px;}
.hero {margin:0 -2.2rem 30px -2.2rem;padding:39px 44px 40px;border-radius:0 0 20px 20px;
    min-height:160px;background:linear-gradient(110deg,#14283F 0%,#184E7B 73%,#147C91 130%);}
.hero h1 {font-size:clamp(1.65rem,2.35vw,2.55rem);max-width:1140px;margin:15px 0 0;}
.hero-kicker {letter-spacing:2.1px;}
.section-row {margin:31px 0 15px;}
.section-title {font-size:1.21rem;color:#163754;}
.chart-head {font-size:1rem;margin-bottom:6px;}
[data-testid="stVerticalBlockBorderWrapper"] > div[style*="border"] {
    border:1px solid #DFE9F4!important;border-radius:16px!important;background:#FFF!important;
    box-shadow:0 7px 24px rgba(18,56,91,.035)!important;
}
[data-testid="stMetric"] {border:1px solid #E2EBF4!important;border-radius:13px;
    box-shadow:0 5px 24px rgba(23,61,99,.045);padding:19px 21px;}
[data-testid="stMetricValue"] div {font-size:1.95rem!important;color:#1A4B78!important;}
.study-text {padding:25px 29px;border-left:4px solid #2487B4;color:#465F78;line-height:1.75;}
.summary-card {background:#FFF;border:1px solid #E1EAF4;border-radius:15px;
    border-top:4px solid #389AC0;box-shadow:0 4px 20px rgba(28,68,97,.035);
    padding:22px 23px;min-height:160px;}
.summary-top {font-size:.67rem;color:#3286A9;letter-spacing:1.7px;font-weight:850;}
.summary-heading {font-size:1.12rem;color:#153A60;font-weight:800;margin:11px 0 9px;}
.summary-detail {font-size:.88rem;color:#60768A;line-height:1.63;}
.mini-stat {background:#FFF;border:1px solid #E0EAF4;border-radius:15px;padding:22px 24px;
    display:flex;flex-direction:column;gap:10px;box-shadow:0 5px 22px rgba(18,52,87,.035);}
.mini-stat span {font-size:.81rem;color:#637A90;font-weight:650;}
.mini-stat strong {font-size:1.85rem;color:#215784;font-weight:850;letter-spacing:-.5px;}
.timeline {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:17px;margin:12px 0 17px;}
.timeline-step {position:relative;background:linear-gradient(160deg,#FFF 0%,#F6FAFE 100%);
    border:1px solid #DFE8F1;border-radius:16px;padding:22px 20px 24px;min-height:150px;
    box-shadow:0 5px 24px rgba(23,61,99,.04);}
.timeline-step:not(:last-child):after {content:'→';color:#42A1BC;position:absolute;right:-16px;top:43%;
    z-index:2;font-size:23px;font-weight:800;}
.step-num {display:grid;place-items:center;width:35px;height:35px;border-radius:50%;background:#E3F1F8;
    color:#236D9B;font-size:.78rem;font-weight:850;margin-bottom:17px;}
.timeline-step strong {display:block;font-size:.89rem;color:#203C59;line-height:1.45;}
@media(max-width:980px) {
    .timeline{grid-template-columns:repeat(2,minmax(0,1fr));}
    .timeline-step:nth-child(2):after{display:none;}
}
@media(max-width:650px) {
    .timeline{grid-template-columns:1fr;}
    .timeline-step:after{display:none!important;}
    .hero{margin:0 -.8rem 24px -.8rem;padding:27px 21px 30px;}
    [data-testid="stMainBlockContainer"],.block-container {padding:0 .8rem 2rem .8rem!important;}
}


/* Polished refinements — same navy / blue / teal identity */
.hero {min-height: 188px;padding-top:34px;padding-bottom:34px;}
.hero h1 {margin:11px 0 12px;line-height:1.19;}
.hero p.hero-description {
    font-size:.95rem;line-height:1.7;max-width:1080px;margin:0;
    color:#D8EAF6;font-weight:450;letter-spacing:.02px;
}
.research-kpi {background:#fff;border:1px solid #DFEAF4;border-radius:16px;
    min-height:136px;box-shadow:0 5px 18px rgba(20,40,63,.04);
    padding:19px 22px 18px;position:relative;overflow:hidden;
}
.research-kpi:before {content:'';position:absolute;left:0;top:0;right:0;height:4px;
    background:var(--kpi-accent);}
.research-kpi-head {display:flex;justify-content:space-between;align-items:center;gap:12px;}
.research-kpi-head>span:first-child {font-size:.82rem;font-weight:740;color:#516B85;}
.research-kpi strong {display:block;font-size:2.25rem;letter-spacing:-.8px;color:#173D61;
    font-weight:850;margin-top:12px;line-height:1.1;}
.research-kpi-glyph {background:var(--kpi-soft);color:var(--kpi-accent);
    width:36px;height:36px;border-radius:10px;font-size:1.1rem;
    display:grid;place-items:center;font-weight:850;}
.kpi-blue {--kpi-accent:#316EB5;--kpi-soft:#E6F1FC;background:linear-gradient(145deg,#fff 55%,#F2F8FF);}
.kpi-teal {--kpi-accent:#159B9A;--kpi-soft:#E1F6F1;background:linear-gradient(145deg,#fff 55%,#F0FBF8);}
.kpi-indigo {--kpi-accent:#6879B8;--kpi-soft:#EDEFFD;background:linear-gradient(145deg,#fff 55%,#F7F7FF);}
.kpi-sky {--kpi-accent:#399AC3;--kpi-soft:#E7F5FA;background:linear-gradient(145deg,#fff 55%,#F4FBFD);}
.timeline {gap:14px;margin-top:17px;}
.timeline-step {padding:18px 20px 22px;min-height:173px;
    background:#fff;border:1px solid #DFEAF4;border-top:4px solid var(--step-accent);
    box-shadow:0 5px 17px rgba(23,61,99,.04);}
.timeline-blue {--step-accent:#316EB5;--step-soft:#EAF2FF;}
.timeline-teal {--step-accent:#159B9A;--step-soft:#E7F8F3;}
.timeline-indigo {--step-accent:#6879B8;--step-soft:#EEEEFF;}
.timeline-sky {--step-accent:#399AC3;--step-soft:#E8F7FC;}
.timeline-step-top {display:flex;justify-content:space-between;align-items:center;gap:10px;}
.timeline-step .step-num {width:38px;height:38px;background:var(--step-soft);color:var(--step-accent);
    font-size:.82rem;margin:0;}
.timeline-step .step-dots {font-size:.9rem;color:#BCD1E2;letter-spacing:2px;}
.timeline-step strong {font-size:.87rem;color:#153B5C;margin-top:15px;}
.timeline-step p {font-size:.77rem;line-height:1.6;color:#6A8095;margin:8px 0 0;}
.timeline-step:not(:last-child):after {color:#6EADCC;}
.summary-card {min-height:190px;background:linear-gradient(165deg,#FFF 65%,#F6FAFD);
    border-top:4px solid #399AC3;}
.summary-detail {font-size:.85rem;line-height:1.7;}
.study-text {font-size:.92rem;line-height:1.82;}
@media(max-width:650px){
    .hero {min-height:176px;padding:24px 21px 28px;}
    .research-kpi {min-height:112px;padding:14px;}
    .research-kpi strong {font-size:1.85rem;}
    .timeline-step {min-height:135px;}
}
</style>
""",
    unsafe_allow_html=True,
)


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def hero(title: str, description: str = "") -> None:
    subtitle = f'<p class="hero-description">{esc(description)}</p>' if description else ""
    st.markdown(
        f'<section class="hero"><div class="hero-kicker">CAPSTONE PROJECT II</div>'
        f'<h1>{esc(title)}</h1>{subtitle}</section>',
        unsafe_allow_html=True,
    )


def section(heading: str) -> None:
    st.markdown(f'<div class="section-row"><div class="section-title">{esc(heading)}</div></div>',
                unsafe_allow_html=True)


def insight(kicker: str, heading: str, body: str) -> None:
    st.markdown(
        f'<div class="insight"><div class="eyebrow">{esc(kicker)}</div>'
        f'<h3>{esc(heading)}</h3><p>{esc(body)}</p></div>',
        unsafe_allow_html=True,
    )


def chart_card(title: str, fig: go.Figure, height: int = 345, key: str | None = None) -> None:
    with st.container(border=True):
        st.markdown(f'<div class="chart-head">{esc(title)}</div>', unsafe_allow_html=True)
        chart(fig, height=height, key=key)


def chart(fig: go.Figure, height: int = 345, key: str | None = None) -> None:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, Arial, sans-serif", color=INK, size=12),
        margin=dict(l=13, r=14, t=18, b=22),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=11)),
        hoverlabel=dict(bgcolor=NAVY, font_color="#FFFFFF", font_size=12),
    )
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor="#DDE7F1", tickfont_color=MUTED)
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor="#DDE7F1", tickfont_color=MUTED)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True}, key=key)


def stacked_fields(part: pd.DataFrame, height: int = 345) -> go.Figure:
    a = part.groupby("display_field")[["severe_flags", "mild_flags"]].sum().reindex(FIELDS, fill_value=0)
    fig = go.Figure()
    for col, label, color in [("severe_flags", "Severe", SEVERE), ("mild_flags", "Mild", MILD)]:
        fig.add_bar(
            y=a.index, x=a[col], name=label, orientation="h", marker_color=color,
            text=a[col], textposition="inside", textfont=dict(color="white", size=12),
            hovertemplate="%{y}<br>" + label + " issues reported: %{x}<extra></extra>",
        )
    fig.update_layout(barmode="stack", bargap=.31, showlegend=True)
    fig.update_yaxes(categoryorder="array", categoryarray=list(reversed(FIELDS)), title=None)
    fig.update_xaxes(title="Potential issues reported", dtick=20)
    return fig


def topic_compare(part: pd.DataFrame) -> go.Figure:
    data = (part.groupby(["display_field", "subject_origin"])["total_issues"]
            .sum().unstack(fill_value=0).reindex(FIELDS, fill_value=0))
    fig = go.Figure()
    for origin, label, color in [
        ("Team-selected (imposed)", "Team-selected", BLUE),
        ("AI-selected (free)", "AI-selected", TEAL),
    ]:
        values = data[origin] if origin in data else [0] * len(data)
        fig.add_bar(x=data.index, y=values, name=label, marker_color=color,
                    text=values, textposition="outside",
                    hovertemplate="%{x}<br>" + label + ": %{y}<extra></extra>")
    fig.update_layout(barmode="group", bargap=.30, bargroupgap=.10)
    fig.update_yaxes(title="Potential issues reported")
    fig.update_xaxes(title=None, tickangle=-13)
    return fig


def evaluator_bars(part: pd.DataFrame, height: int = 350) -> go.Figure:
    a = part.groupby("evaluator")[["severe_flags", "mild_flags"]].sum().reindex(MODELS, fill_value=0)
    fig = go.Figure()
    for c, lab, color in [("severe_flags", "Severe", SEVERE), ("mild_flags", "Mild", MILD)]:
        fig.add_bar(x=a.index, y=a[c], name=lab, marker_color=color,
                    hovertemplate="%{x}<br>"+lab+": %{y}<extra></extra>")
    fig.update_layout(barmode="stack", bargap=.34)
    fig.update_yaxes(title="Potential issues reported")
    fig.update_xaxes(title=None)
    return fig


def severity_donut(part: pd.DataFrame) -> go.Figure:
    severe = int(part["severe_flags"].sum())
    mild = int(part["mild_flags"].sum())
    fig = go.Figure(go.Pie(
        labels=["Severe", "Mild"], values=[severe, mild], hole=.72,
        marker=dict(colors=[SEVERE, MILD]),
        textinfo="percent", textposition="outside",
        hovertemplate="%{label}: %{value} reported items (%{percent})<extra></extra>",
        sort=False, showlegend=True,
    ))
    fig.add_annotation(text=f"<b>{severe+mild:,}</b><br>reported items", x=.5, y=.5,
                       xref="paper", yref="paper", showarrow=False,
                       font=dict(size=16, color=INK))
    fig.update_layout(legend=dict(orientation="h", x=.5, xanchor="center", y=-.08))
    return fig


def comparison_by_model(all_data: pd.DataFrame) -> go.Figure:
    gp = (all_data.groupby(["experiment", "evaluator"])
          .agg(issues=("total_issues", "sum"), reviews=("article_id", "size"))
          .reset_index())
    gp["mean"] = gp["issues"] / gp["reviews"]
    fig = go.Figure()
    for ex, color in [(1, BLUE), (2, TEAL)]:
        p = gp[gp.experiment == ex].set_index("evaluator").reindex(MODELS)
        fig.add_bar(
            x=MODELS, y=p["mean"], marker_color=color, name=f"Experiment {ex}",
            text=[f"{x:.2f}" for x in p["mean"]], textposition="outside",
            hovertemplate="%{x}<br>" + f"Experiment {ex}: " + "%{y:.2f} items per review<extra></extra>",
        )
    fig.update_layout(barmode="group", bargap=.27, bargroupgap=.13)
    fig.update_yaxes(title="Reported items per article review", rangemode="tozero")
    fig.update_xaxes(title=None)
    return fig


def comparison_by_field(all_data: pd.DataFrame) -> go.Figure:
    gp = (all_data.groupby(["experiment", "display_field"])
          .agg(issues=("total_issues", "sum"), reviews=("article_id", "size"))
          .reset_index())
    gp["mean"] = gp.issues / gp.reviews
    fig = go.Figure()
    for ex, color in [(1, BLUE), (2, TEAL)]:
        p = gp[gp.experiment == ex].set_index("display_field").reindex(FIELDS)
        fig.add_bar(
            x=FIELDS, y=p["mean"], name=f"Experiment {ex}", marker_color=color,
            text=[f"{x:.2f}" for x in p["mean"]], textposition="outside",
            hovertemplate="%{x}<br>" + f"Experiment {ex}: " + "%{y:.2f} reported items per review<extra></extra>",
        )
    fig.update_layout(barmode="group", bargap=.29)
    fig.update_yaxes(title="Items reported per article review")
    fig.update_xaxes(title=None, tickangle=-13)
    return fig


def leading_articles(part: pd.DataFrame, limit: int = 9) -> go.Figure:
    totals = (part.groupby(["display_field", "article_id"])["total_issues"]
              .sum().reset_index().sort_values("total_issues", ascending=False).head(limit))
    labels = [f"{r.display_field} · {r.article_id}" for r in totals.itertuples()]
    fig = go.Figure(go.Bar(
        y=labels[::-1], x=totals.total_issues.to_list()[::-1], orientation="h",
        marker=dict(color=totals.total_issues.to_list()[::-1],
                    colorscale=[[0,"#8FD8DF"],[.5,"#378DBD"],[1,"#184D8A"]], showscale=False),
        text=totals.total_issues.to_list()[::-1], textposition="outside",
        hovertemplate="%{y}<br>Reported issues: %{x}<extra></extra>",
    ))
    fig.update_layout(showlegend=False, bargap=.29)
    fig.update_xaxes(title="AI-reported issues", rangemode="tozero")
    fig.update_yaxes(title=None, automargin=True)
    return fig


def field_ranking(part: pd.DataFrame) -> go.Figure:
    totals = part.groupby("display_field")["total_issues"].sum().reindex(FIELDS).sort_values()
    fig = go.Figure(go.Bar(
        y=totals.index, x=totals.to_list(), orientation="h", marker_color=BLUE,
        text=totals.to_list(), textposition="outside",
        hovertemplate="%{y}<br>Reported issues: %{x}<extra></extra>",
    ))
    fig.update_layout(showlegend=False, bargap=.32)
    fig.update_xaxes(title="AI-reported issues", rangemode="tozero")
    fig.update_yaxes(title=None)
    return fig


def evaluator_horizontal(part: pd.DataFrame) -> go.Figure:
    totals = part.groupby("evaluator")["total_issues"].sum().reindex(MODELS).sort_values()
    fig = go.Figure(go.Bar(
        y=totals.index, x=totals.to_list(), orientation="h", marker_color=TEAL,
        text=totals.to_list(), textposition="outside",
        hovertemplate="%{y}<br>Reported issues: %{x}<extra></extra>",
    ))
    fig.update_layout(showlegend=False, bargap=.33)
    fig.update_xaxes(title="AI-reported issues", rangemode="tozero")
    fig.update_yaxes(title=None)
    return fig


def article_chart(part: pd.DataFrame) -> go.Figure:
    p = (part.groupby("evaluator")[["severe_flags", "mild_flags"]]
         .sum().reindex(MODELS, fill_value=0))
    fig = go.Figure()
    for col, label, color in [("severe_flags", "Severe", SEVERE), ("mild_flags", "Mild", MILD)]:
        fig.add_bar(x=p.index, y=p[col], marker_color=color, name=label,
                    hovertemplate="%{x}<br>"+label+": %{y}<extra></extra>")
    fig.update_layout(barmode="stack", bargap=.37)
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="Reported items", dtick=2)
    return fig


# ----------------------------- INPUT DATA -----------------------------
@st.cache_data(show_spinner=False)
def load_data(csv_bytes: bytes) -> pd.DataFrame:
    frame = pd.read_csv(io.BytesIO(csv_bytes), encoding="utf-8-sig")
    missing = sorted(REQUIRED - set(frame.columns))
    if missing:
        raise ValueError("Missing data columns: " + ", ".join(missing))
    frame["experiment"] = pd.to_numeric(frame["experiment"], errors="raise").astype(int)
    if not frame["experiment"].isin([1, 2]).all():
        raise ValueError("Unexpected experiment number; only 1 and 2 are supported.")
    for col in ["severe_flags", "mild_flags"]:
        vals = pd.to_numeric(frame[col], errors="raise")
        if vals.isna().any() or (vals < 0).any() or (vals % 1 != 0).any():
            raise ValueError(f"{col} must contain whole numbers greater than or equal to zero.")
        frame[col] = vals.astype(int)
    if frame.duplicated(["experiment", "academic_field", "article_id", "evaluator"]).any():
        raise ValueError("Duplicate experiment, field, article and evaluator combinations found.")
    frame["display_field"] = frame["academic_field"].replace(FIELD_MAPPING)
    if not frame["display_field"].isin(FIELDS).all():
        raise ValueError("Dataset contains an unexpected academic field.")
    if not frame["evaluator"].isin(MODELS).all():
        raise ValueError("Dataset contains an unexpected evaluating model.")
    if ((frame.experiment == 2) & (frame.subject_origin != "AI-selected only")).any():
        raise ValueError("Experiment 2 must include AI-selected subjects only.")
    frame["total_issues"] = frame.severe_flags + frame.mild_flags
    frame["has_reported_issue"] = frame.total_issues.gt(0)
    frame["experiment_name"] = frame.experiment.map(EXPERIMENT_NAMES)
    return frame


# ----------------------------- LEFT NAV -------------------------------
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">II</div>'
        '<div><div class="brand-text">Comparative<br>LLM Analysis</div>'
        '<div class="brand-sub">CAPSTONE PROJECT II</div></div></div>'
        '<div class="nav-head">PAGES</div>',
        unsafe_allow_html=True,
    )
    page = st.radio("Navigation", NAV, label_visibility="collapsed", key="navigation")
    st.markdown('<div class="nav-footer">COMPARATIVE LLM RESEARCH</div>', unsafe_allow_html=True)

file_path = Path(__file__).with_name("llm_results.csv")
if not file_path.exists():
    st.error("The research results file is missing. Keep llm_results.csv beside streamlit_app.py.")
    st.stop()
try:
    data = load_data(file_path.read_bytes())
except (ValueError, pd.errors.ParserError, UnicodeError) as ex:
    st.error(f"Could not read the research results: {ex}")
    st.stop()

exp1 = data[data.experiment == 1].copy()
exp2 = data[data.experiment == 2].copy()
unique_articles = data.groupby(["experiment", "display_field", "article_id"]).ngroups


def simple_metrics(part: pd.DataFrame) -> None:
    article_count = part.groupby(["display_field", "article_id"]).ngroups
    one, two, three, four = st.columns(4, gap="medium")
    one.metric("Articles", f"{article_count:,}")
    two.metric("Issues reported by AI", f"{int(part.total_issues.sum()):,}",
               help="The combined severe and mild issues recorded by the five AI evaluators.")
    three.metric("Severe", f"{int(part.severe_flags.sum()):,}")
    four.metric("Mild", f"{int(part.mild_flags.sum()):,}")


def summary_card(label: str, headline: str, detail: str) -> None:
    st.markdown(
        f'<div class="summary-card"><div class="summary-top">{esc(label)}</div>'
        f'<div class="summary-heading">{esc(headline)}</div>'
        f'<div class="summary-detail">{esc(detail)}</div></div>',
        unsafe_allow_html=True,
    )


def number_card(label: str, value: str, variant: str = "blue", glyph: str = "✦") -> None:
    allowed = {"blue", "teal", "indigo", "sky"}
    accent = variant if variant in allowed else "blue"
    st.markdown(
        f'<div class="research-kpi kpi-{accent}">'
        f'<div class="research-kpi-head"><span>{esc(label)}</span>'
        f'<span class="research-kpi-glyph" aria-hidden="true">{esc(glyph)}</span></div>'
        f'<strong>{esc(value)}</strong></div>',
        unsafe_allow_html=True,
    )


def research_steps() -> None:
    steps = [
        ("01", "Prepare research questions", "Set team-selected questions and obtain AI-selected topics.", "blue"),
        ("02", "Generate and collect articles", "Request scientific articles with titles, 500 words and ten academic references.", "teal"),
        ("03", "Evaluate the articles", "Give collected articles to the five LLMs for possible hallucination assessment.", "indigo"),
        ("04", "Review the findings", "Organize the recorded results in Excel and compare academic fields and topic groups.", "sky"),
    ]
    cards = ''.join(
        f'<div class="timeline-step timeline-{color}">'
        f'<div class="timeline-step-top"><span class="step-num">{n}</span>'
        f'<span class="step-dots" aria-hidden="true">•••</span></div>'
        f'<strong>{esc(label)}</strong><p>{esc(detail)}</p></div>'
        for n, label, detail, color in steps
    )
    st.markdown(f'<div class="timeline">{cards}</div>', unsafe_allow_html=True)


def table_for_fields(part: pd.DataFrame) -> pd.DataFrame:
    out = (part.groupby("display_field")
           .agg(Articles=("article_id", "nunique"), Severe=("severe_flags", "sum"),
                Mild=("mild_flags", "sum"), Reviews=("article_id", "size"),
                Reported_items=("total_issues", "sum"))
           .reindex([field for field in FIELDS if field in part["display_field"].unique()]).reset_index())
    out["Items per review"] = (out["Reported_items"] / out["Reviews"]).round(2)
    out = out.rename(columns={"display_field": "Academic field", "Reported_items": "Reported items"})
    return out.drop(columns=["Reviews"])



# ------------------- APPROVED WORKBOOK FINDINGS ------------------------
# Main research findings are loaded from the user-provided "Experimnet 1 Findings"
# and "Experimnet 2 Findings" summary sheets. These source totals differ from
# some detailed evaluator tabs. Never back-calculate or invent severity amounts
# to force the detailed rows to match the approved summary.
@st.cache_data(show_spinner=False)
def load_findings(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8-sig")
    expected = {"experiment", "academic_field", "topic_type", "reported_issues"}
    if not expected.issubset(df.columns):
        raise ValueError("The findings summary is missing required columns.")
    df["experiment"] = pd.to_numeric(df.experiment, errors="raise").astype(int)
    df["reported_issues"] = pd.to_numeric(df.reported_issues, errors="raise").astype(int)
    assert df[df.experiment == 1].reported_issues.sum() == 407
    assert df[df.experiment == 2].reported_issues.sum() == 171
    return df

findings_path = Path(__file__).with_name("study_findings.csv")
if not findings_path.is_file():
    st.error("Missing study_findings.csv. Keep it beside streamlit_app.py.")
    st.stop()
findings = load_findings(str(findings_path))


def summary_view(ex: int, field: str = "All academic fields") -> pd.DataFrame:
    df = findings[findings.experiment.eq(ex)].copy()
    if field != "All academic fields":
        df = df[df.academic_field.eq(field)]
    return df


def study_totals(ex: int, field: str = "All academic fields") -> dict:
    q = summary_view(ex, field)
    return {"all": int(q.reported_issues.sum()),
            "team": int(q.loc[q.topic_type.eq("Team-selected"), "reported_issues"].sum()),
            "ai": int(q.loc[q.topic_type.eq("AI-selected"), "reported_issues"].sum())}


def approved_metrics(ex: int, field: str) -> None:
    t = study_totals(ex, field)
    count = (10 if ex == 1 else 5) * (len(FIELDS) if field == "All academic fields" else 1)
    if ex == 1:
        a,b,c,d=st.columns(4, gap="medium")
        a.metric("Articles",count)
        b.metric("Total reported potential issues",t["all"])
        c.metric("Team-selected",t["team"])
        d.metric("AI-selected",t["ai"])
    else:
        a,b,c=st.columns(3, gap="medium")
        a.metric("Articles",count)
        b.metric("Total reported potential issues",t["all"])
        c.metric("Topic selection","AI only")


def approved_topic_chart(q: pd.DataFrame) -> go.Figure:
    ordered=[field for field in FIELDS if field in q.academic_field.unique()]
    grid=q.pivot_table(index="academic_field",columns="topic_type",values="reported_issues",aggfunc="sum",fill_value=0).reindex(ordered,fill_value=0)
    fig=go.Figure()
    for col,lab,color in [("Team-selected","Team-selected",BLUE),("AI-selected","AI-selected",TEAL)]:
        values=grid[col].tolist() if col in grid else [0]*len(grid)
        fig.add_bar(name=lab,x=grid.index.tolist(),y=values,marker_color=color,text=values,textposition="outside",hovertemplate="%{x}<br>"+lab+": %{y}<extra></extra>")
    fig.update_layout(barmode="group",bargap=.31)
    fig.update_xaxes(tickangle=-15,title=None)
    fig.update_yaxes(title="Reported potential issues")
    return fig


def approved_field_chart(q: pd.DataFrame) -> go.Figure:
    ordered=[field for field in FIELDS if field in q.academic_field.unique()]
    data=q.groupby("academic_field").reported_issues.sum().reindex(ordered).sort_values()
    fig=go.Figure(go.Bar(x=data.to_list(),y=data.index,orientation="h",marker_color=BLUE,
                         text=data.to_list(),textposition="outside",
                         hovertemplate="%{y}<br>Reported potential issues: %{x}<extra></extra>"))
    fig.update_layout(showlegend=False,bargap=.32)
    fig.update_xaxes(title="Reported potential issues",rangemode="tozero")
    fig.update_yaxes(title=None)
    return fig


def approved_compare_chart() -> go.Figure:
    fig=go.Figure()
    for ex,color in [(1,BLUE),(2,TEAL)]:
        q=summary_view(ex).groupby("academic_field").reported_issues.sum().reindex(FIELDS)
        fig.add_bar(x=FIELDS,y=q.to_list(),name=f"Experiment {ex}",marker_color=color,
                    text=q.to_list(),textposition="outside",
                    hovertemplate="%{x}<br>Experiment "+str(ex)+": %{y}<extra></extra>")
    fig.update_layout(barmode="group",bargap=.3)
    fig.update_xaxes(tickangle=-15,title=None)
    fig.update_yaxes(title="Reported potential issues (different article counts)")
    return fig


def exp_findings(ex: int, field: str) -> None:
    """Chapter 4 findings: sourced exclusively from study_findings.csv."""
    q = summary_view(ex, field)
    totals = study_totals(ex, field)
    by_field = q.groupby("academic_field").reported_issues.sum()
    all_fields = field == "All academic fields"
    if ex == 1:
        if all_fields:
            a, b = st.columns(2, gap="medium")
            with a:
                summary_card("TOPIC COMPARISON", "214 AI-selected · 193 team-selected",
                    "In Experiment 1, AI-selected topics received 21 more reported potential issues than team-selected topics. The comparison covers ten articles in each academic field.")
            with b:
                summary_card("ACADEMIC FIELDS", "Psychology 99 · Philosophy 64",
                    "Psychology had the highest reported total (99), followed by Chemistry (87), Medical Studies (83), Mathematics & Physics (74), and Philosophy (64).")
        else:
            a, b = st.columns(2, gap="medium")
            with a:
                summary_card("FIELD RESULT", f"{field}: {totals['all']}",
                    "This is the combined count of potential issues reported in the Experiment 1 findings for this academic field.")
            with b:
                diff = totals['ai'] - totals['team']
                summary_card("TOPIC COMPARISON", f"{totals['ai']} AI-selected · {totals['team']} team-selected",
                    f"AI-selected topics received {diff} more reported potential issues than team-selected topics in {field}. These are model assessments rather than verified factual errors.")
    else:
        if all_fields:
            a, b = st.columns(2, gap="medium")
            with a:
                summary_card("EXPERIMENT 2", "171 reported potential issues",
                    "The five models assessed five articles per field, making 25 articles in total. Every research subject in this experiment was proposed by AI.")
            with b:
                summary_card("ACADEMIC FIELDS", "Psychology 56 · Philosophy 12",
                    "Psychology had the highest reported total (56), followed by Chemistry (45), Medical Studies (30), Mathematics & Physics (28), and Philosophy (12).")
        else:
            a, b = st.columns(2, gap="medium")
            with a:
                summary_card("FIELD RESULT", f"{field}: {totals['all']}",
                    "This is the count of potential issues recorded for this field in the Experiment 2 findings workbook.")
            with b:
                summary_card("TOPIC SELECTION", "AI-proposed subjects",
                    "All five articles in this field were selected from AI-proposed research subjects. Experiment 2 has no team-selected group.")


def model_specific_findings(ex: int, field: str = "All academic fields") -> None:
    """Show what each reviewing model reported, not an authorship-error ranking."""
    details = data[data.experiment.eq(ex)]
    if field != "All academic fields":
        details = details[details.display_field.eq(field)]
        q = details.groupby("evaluator").total_issues.sum().reindex(MODELS, fill_value=0)
        highest = q.idxmax()
        n = int(q.max())
        total_detail = int(q.sum())
        total_summary = study_totals(ex, field)["all"]
        st.markdown(f"**Model-specific finding:** In {field}, **{highest}** reported the most potential issues (**{n}**) when reviewing the articles. "
                    f"Other models reported: " + ", ".join(f"{model} {int(q[model])}" for model in MODELS if model != highest) + ".")
        if total_detail != total_summary:
            st.caption(f"The detailed model assessments add to {total_detail} for this field, while the final findings summary records {total_summary}. "
                       "These two sources need checking before presenting a combined model-and-field total.")
    elif ex == 1:
        st.markdown("**Which AI models reported the issues?** In Psychology (**99** in total), **Claude reported 34**, "
                    "Copilot 21, ChatGPT 19, DeepSeek 18, and Gemini 7. "
                    "In Medical Studies, Claude reported the most (**31 of 83**), while DeepSeek reported the most in Philosophy (**20 of 64**).")
        st.caption("For Chemistry and Mathematics & Physics, the detailed model counts do not add up to the same totals as the final findings summary; "
                   "their model-level ranking should be confirmed before being treated as final.")
    else:
        st.markdown("**Which AI models reported the issues?** In Psychology (**56** in total), **Copilot reported the most (17)**, "
                    "followed by ChatGPT (13), DeepSeek (12), Gemini (9), and Claude (5). "
                    "Claude reported the most in Chemistry (**17 of 45**) and Medical Studies (**10 of 30**); "
                    "ChatGPT led in Mathematics & Physics (**7 of 28**), and DeepSeek in Philosophy (**6 of 12**).")


def field_model_leaders(ex: int) -> pd.DataFrame:
    """Model reporting the greatest number per field, separately from field-approved summary."""
    detailed = data[data.experiment.eq(ex)]
    rows = []
    for fld in FIELDS:
        q = detailed[detailed.display_field.eq(fld)]
        per = q.groupby("evaluator").total_issues.sum().reindex(MODELS,fill_value=0)
        lead = per.idxmax()
        summary_total = study_totals(ex, fld)["all"]
        detail_total = int(per.sum())
        rows.append({"Academic Field": fld, "Model reporting the most": lead,
                     "Reported by model": int(per.max()),
                     "Field total (summary)": summary_total,
                     "Status": "Matches" if detail_total == summary_total else "Totals differ"})
    return pd.DataFrame(rows)


def reported_issue_note() -> None:
    st.caption("These counts describe possible issues reported by the models while reviewing articles. They do not show how many factual errors each model made when writing its own articles.")


def exp2_model_chart() -> go.Figure:
    """The detailed Experiment 2 model assessments reconcile exactly to the 171-item study summary."""
    sub = exp2.groupby("evaluator")["total_issues"].sum().reindex(MODELS)
    fig = go.Figure(go.Bar(
        x=sub.index.to_list(), y=sub.to_list(), marker_color=[BLUE,TEAL,"#537FC4","#618BB3","#2796AD"],
        text=sub.to_list(),textposition="outside",
        hovertemplate="%{x}: %{y} possible issues reported<extra></extra>"
    ))
    fig.update_layout(showlegend=False, bargap=.40)
    fig.update_xaxes(title=None)
    fig.update_yaxes(title="Possible issues reported")
    return fig


def qualitative_models() -> None:
    observations = [
      ("ChatGPT", "Clear, detailed articles and generally strong adherence to the requested document format."),
      ("Microsoft Copilot", "Organized academic explanations and reference lists."),
      ("Google Gemini", "Relevant scientific articles, although some citation details were incomplete."),
      ("Claude", "Clear writing, with some variation in word count and accessibility of reference links."),
      ("DeepSeek", "Useful scientific explanations, but separate Word documents were not consistently provided."),
    ]
    for idx, (name, detail) in enumerate(observations):
        st.markdown(f'<div class="def-row" style="margin-bottom:9px;min-height:auto"><div class="def-title">{esc(name)}</div><p>{esc(detail)}</p></div>',unsafe_allow_html=True)

# ------------------------------ SCREENS -------------------------------
if page == "Overview":
    hero("Comparative Analysis of Large Language Models",
         "Capstone Project II explores how five AI models generate scientific articles and assess possible hallucinations in five academic fields.")
    kpis = st.columns(4, gap="medium")
    for col, label, value, accent, symbol in [
        (kpis[0], "Large language models", "5", "blue", "◈"),
        (kpis[1], "Academic fields", "5", "teal", "✧"),
        (kpis[2], "Experiment 1 articles", "50", "indigo", "▤"),
        (kpis[3], "Experiment 2 articles", "25", "sky", "▣"),
    ]:
        with col:
            number_card(label, value, accent, symbol)

    section("About the Research")
    st.markdown('''<div class="study-text">
        This project investigates scientific article generation and hallucination assessment using
        <strong>ChatGPT, Microsoft Copilot, Google Gemini, Claude and DeepSeek</strong>.
        The work covers <strong>Chemistry, Philosophy, Mathematics &amp; Physics,
        Medical Studies and Psychology</strong>.
        <p style="margin:13px 0 0">In Experiment 1, articles included questions selected by our team
        and additional subjects chosen by AI. In Experiment 2, the subjects were proposed by AI.
        We asked the same five models to review the resulting article sets and classify possible
        hallucinations as severe, mild or no hallucination. The reported results were organized
        in Excel and presented in this dashboard.</p></div>''',unsafe_allow_html=True)

    section("Research Process")
    research_steps()
    section("The Two Experiments")
    left, right = st.columns(2, gap="medium")
    with left:
        summary_card("EXPERIMENT 1", "Team-selected and AI-selected topics",
            "Ten articles from each of the five fields (50 in total). Each model reviewed the same ten-article field set, and the results were compared by subject type and academic field.")
    with right:
        summary_card("EXPERIMENT 2", "AI-proposed subjects only",
            "Five articles from each of the five fields (25 in total). All research topics were AI-proposed, with no team-selected topic comparison.")

    section("Key Findings")
    a, b, c = st.columns(3, gap="medium")
    with a:
        summary_card("EXPERIMENT 1", "407 reported potential issues",
            "Psychology recorded 99 reported potential issues across the five reviewing models. Claude reported the most within this field (34), followed by Copilot (21).")
    with b:
        summary_card("EXPERIMENT 2", "171 reported potential issues",
            "Psychology recorded 56 potential issues: Copilot reported the most (17), followed by ChatGPT (13). All Experiment 2 topics were AI-proposed.")
    with c:
        summary_card("EXPERIMENT 1 SUBJECTS", "214 AI-selected · 193 team-selected",
            "AI-selected topics received 21 more reported potential issues. This is not an independently verified accuracy result.")
    reported_issue_note()

elif page in ("Experiment 1", "Experiment 2"):
    ex = 1 if page == "Experiment 1" else 2
    hero(page,
        "Ten articles in each field: five based on team-selected questions and five on AI-selected subjects. The five LLMs reviewed each ten-article set."
        if ex == 1 else
        "Five articles in each field, all based on AI-proposed subjects. The five LLMs assessed each five-article set.")
    selected_field = st.selectbox("Academic Field", ["All academic fields"] + FIELDS, key=f"field_select_{ex}")
    q = summary_view(ex, selected_field)
    approved_metrics(ex, selected_field)
    section("Results by Academic Field")
    if ex == 1:
        chart_card("Team-selected and AI-selected Topics", approved_topic_chart(q), height=420, key="exp1_topic_chart")
    else:
        chart_card("Reported Potential Issues by Field", approved_field_chart(q), height=405, key="exp2_field_chart")
    section("Findings")
    exp_findings(ex, selected_field)
    model_specific_findings(ex, selected_field)
    section("Results Table")
    if ex == 1:
        tbl = q.pivot_table(index="academic_field", columns="topic_type", values="reported_issues", aggfunc="sum", fill_value=0)
        tbl = tbl.reindex([f for f in FIELDS if f in q.academic_field.unique()])
        for group in ("Team-selected", "AI-selected"):
            if group not in tbl:
                tbl[group] = 0
        tbl["Total"] = tbl["Team-selected"] + tbl["AI-selected"]
        st.dataframe(tbl.reset_index().rename(columns={"academic_field":"Academic Field"}),hide_index=True,use_container_width=True)
    else:
        tbl = q.groupby("academic_field").reported_issues.sum().reindex([f for f in FIELDS if f in q.academic_field.unique()])
        st.dataframe(tbl.reset_index().rename(columns={"academic_field":"Academic Field", "reported_issues":"Reported potential issues"}),hide_index=True,use_container_width=True)
    reported_issue_note()

elif page == "Model Comparison":
    hero("Model Comparison",
        "Explore the findings by academic field, alongside the five models' observed article-generation behavior and their recorded Experiment 2 assessments.")
    section("Comparison Across Academic Fields")
    chart_card("Experiment 1 and Experiment 2 — Findings by Field", approved_compare_chart(), height=430, key="field_comparison")
    st.caption("The experiments contain different numbers of articles: ten per field in Experiment 1 and five per field in Experiment 2.")

    section("Experiment 2 — Reports by Model")
    chart_card("Possible Issues Identified by Each Model", exp2_model_chart(), height=360, key="exp2_models")
    a, b = st.columns(2, gap="medium")
    with a:
        summary_card("EXPERIMENT 2", "ChatGPT reported 41",
            "ChatGPT recorded the largest number of possible issues when reviewing the 25 articles, followed by Claude (38). These counts describe what the models identified, not which model was most accurate.")
    with b:
        summary_card("OTHER MODEL RESULTS", "Copilot 34 · DeepSeek 34 · Gemini 24",
            "These five model counts total 171 and match the Experiment 2 findings summary. The Experiment 1 model-level totals are not ranked here because the detailed workbook does not reconcile with the final summary.")

    section("Highest Reporting Model in Each Field")
    selected_ex = st.selectbox("Experiment", [1, 2], format_func=lambda x: f"Experiment {x}", key="comparison_model_ex")
    leaders = field_model_leaders(selected_ex)
    st.dataframe(leaders.drop(columns=["Status"]), hide_index=True, use_container_width=True)
    if (leaders.Status != "Matches").any():
        st.caption("Experiment 1 Chemistry and Mathematics & Physics have differences between detailed model counts and the final field summary. Verify before using them for a final ranking.")
    st.caption("A higher reported count means the reviewing AI identified more possible issues; it does not prove that its own articles were less accurate or that its assessments were correct.")
    section("Article-Generation Observations")
    qualitative_models()
    reported_issue_note()

elif page == "Hallucination Analysis":
    hero("Hallucination Analysis",
        "Explore how the number of possible hallucinations reported by the models changed across academic fields and, in Experiment 1, between research subject types.")
    selected = st.segmented_control("Experiment", ["Experiment 1", "Experiment 2"], default="Experiment 1", key="analysis_experiment")
    ex = 1 if selected == "Experiment 1" else 2
    q = summary_view(ex)
    approved_metrics(ex, "All academic fields")
    section("Academic Field Results")
    left, right = st.columns([1.25, 1], gap="large")
    with left:
        chart_card("Reported Potential Issues by Field", approved_field_chart(q), height=405, key=f"analysis_fields_{ex}")
    with right:
        if ex == 1:
            chart_card("Team-selected and AI-selected Topics", approved_topic_chart(q), height=405, key="analysis_subjects")
        else:
            chart_card("Severe and Mild — Detailed Experiment 2 Assessments", severity_donut(exp2), height=405, key="analysis_severity")
    section("Findings")
    exp_findings(ex, "All academic fields")
    model_specific_findings(ex, "All academic fields")
    if ex == 2:
        st.caption("The Experiment 2 detailed assessments record 64 severe and 107 mild items, matching the 171 total in the findings summary.")
    reported_issue_note()

elif page == "Article Explorer":
    hero("Article Explorer",
        "Select one of the collected articles to view how the five LLMs assessed it and how their recorded severe and mild classifications differed.")
    a, b, c = st.columns([1, 1.4, .8], gap="medium")
    ex = a.selectbox("Experiment", [1, 2], format_func=lambda x: f"Experiment {x}", key="article_ex")
    field = b.selectbox("Academic Field", FIELDS, key="article_field")
    ids = data[data.experiment.eq(ex) & data.display_field.eq(field)].article_id.drop_duplicates().tolist()
    ids = sorted(ids, key=lambda s: int(str(s).replace("A", "")))
    article = c.selectbox("Article", ids, key="article_id")
    chosen = data[data.experiment.eq(ex) & data.display_field.eq(field) & data.article_id.eq(article)]
    origin = chosen.subject_origin.iloc[0]
    label = "Team-selected topic" if origin == "Team-selected (imposed)" else "AI-proposed topic"
    st.markdown(f'<div class="article-banner"><span>{esc(field)}</span><strong>{esc(article)}</strong>'
                f'<span>{esc(label)}</span></div>', unsafe_allow_html=True)
    section("Individual Model Assessments")
    left, right = st.columns([1.4, 1], gap="large")
    with left:
        chart_card("Reported Severe and Mild Classifications", article_chart(chosen), height=375, key="article_chart")
    with right:
        counts = chosen.groupby("evaluator").total_issues.sum()
        summary_card("ARTICLE RESULTS", f"{int(counts.sum())} reported potential issues",
            f"For this article, {counts.idxmax()} recorded the largest number ({int(counts.max())}). These figures come from the individual model-assessment tables rather than the final field-level findings summary.")
    section("Article Results Table")
    view = chosen.set_index("evaluator").reindex(MODELS).reset_index()[["evaluator", "severe_flags", "mild_flags", "total_issues"]]
    st.dataframe(view.rename(columns={"evaluator":"Model", "severe_flags":"Severe", "mild_flags":"Mild", "total_issues":"Reported potential issues"}), hide_index=True, use_container_width=True)
    st.download_button("Export Article Results", chosen.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"experiment_{ex}_{field.replace(' ', '_')}_{article}.csv", mime="text/csv")
    if ex == 1:
        st.caption("Experiment 1 article-level counts come from the detailed model worksheets, which differ from the final summary in Chemistry and Mathematics & Physics. They have not been adjusted to force a match.")
    reported_issue_note()
