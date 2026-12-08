from pathlib import Path
from zipfile import BadZipFile

import pandas as pd
import streamlit as st

from data_ingestion import load_sales
from data_validation import validate_sales
from dashboard_pages import (
    overview, profiling, revenue_intelligence, profitability,
    product_intelligence, branch_intelligence, relationships,
    anomalies, pareto_abc, data_explorer,
)
from metrics import transaction_table


st.set_page_config(
    page_title="Elkhalil Silver",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE = Path(__file__).resolve().parent
DATA_FILE = BASE / "Fact Sales.xlsx"


st.markdown("""
<style>
:root {
  --navy:#102A43; --deep:#0B1F35; --blue:#2878E5; --cyan:#4B9BFA;
  --background:#F4F7FC; --card:#FFFFFF; --text:#172B4D;
  --muted:#718096; --border:#E5ECF4; --success:#16A36A;
}
.stApp { background:var(--background); color:var(--text); font-family:"Segoe UI",Arial,sans-serif; }
.block-container { max-width:1450px; padding:5rem 1.5rem 3rem 1.5rem; }
header[data-testid="stHeader"] {
  background:var(--background);
  box-shadow:none;
}
header[data-testid="stHeader"] [data-testid="stToolbar"] { background:transparent; }

@keyframes page-enter {
  from { opacity:0; transform:translateY(8px); }
  to { opacity:1; transform:translateY(0); }
}
.st-key-page-content { animation:page-enter 380ms ease-out both; }
@media (prefers-reduced-motion: reduce) {
  .st-key-page-content { animation:none; }
}

section[data-testid="stSidebar"] {
  background:linear-gradient(180deg,#102A43 0%,#0B1F35 100%);
  border-right:1px solid rgba(255,255,255,.08);
  width:260px;
}
section[data-testid="stSidebar"] > div { padding-top:.8rem; }
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] small { color:#DDE8F3 !important; }
section[data-testid="stSidebar"] [data-baseweb="radio"] { gap:4px; }
section[data-testid="stSidebar"] [role="radiogroup"] label {
  background:transparent; border-radius:8px; padding:.55rem .7rem; margin:.08rem 0;
  border:1px solid transparent; color:#C9D6E5 !important;
}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background:rgba(75,155,250,.16); border-color:rgba(75,155,250,.28);
  color:#FFFFFF !important;
  box-shadow:inset 3px 0 0 #4B9BFA;
}
section[data-testid="stSidebar"] [role="radiogroup"] svg { display:none; }
section[data-testid="stSidebar"] [data-testid="stRadio"] > label:first-child { display:none; }
section[data-testid="stSidebar"] [data-baseweb="select"] > div,
section[data-testid="stSidebar"] [data-baseweb="popover"] > div,
section[data-testid="stSidebar"] [data-baseweb="tag"] {
  background:#FFFFFF !important; color:#172B4D !important;
  border-color:#E5ECF4 !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] span { color:#172B4D !important; }
section[data-testid="stSidebar"] [data-testid="stExpander"] {
  background:rgba(255,255,255,.04); border:1px solid rgba(255,255,255,.10);
  border-radius:8px;
}
section[data-testid="stSidebar"] [data-testid="stExpander"] summary,
section[data-testid="stSidebar"] [data-testid="stExpander"] summary span { color:#FFFFFF !important; }

.brand { display:flex; align-items:center; gap:.7rem; margin:.2rem .15rem 1.15rem; }
.brand-mark { width:38px; height:38px; border-radius:9px; background:#2878E5;
  display:grid; place-items:center; color:white; font-weight:800; letter-spacing:-1px;
  box-shadow:0 8px 20px rgba(40,120,229,.28); }
.brand-name { color:white; font-size:.95rem; font-weight:700; line-height:1.2; }
.brand-name small { display:block; color:#9FB5CC; font-size:.68rem; font-weight:500; margin-top:3px; }
.profile { display:flex; align-items:center; gap:.65rem; margin-top:1.2rem;
  padding:.75rem .55rem 0; border-top:1px solid rgba(255,255,255,.09); }
.avatar { width:34px;height:34px;border-radius:50%;background:#4B9BFA;color:white;
  display:grid;place-items:center;font-size:.75rem;font-weight:700; }
.profile-name { color:white;font-size:.78rem;font-weight:700; }
.profile-role { color:#9FB5CC;font-size:.68rem;margin-top:2px; }

.topbar { min-height:78px; display:flex; align-items:center; justify-content:space-between;
  background:#FFFFFF; border:1px solid #E5ECF4; border-radius:10px;
  padding:.85rem 1.1rem; margin-top:.35rem; margin-bottom:1.35rem; box-shadow:0 4px 18px rgba(16,42,67,.04); }
.topbar-title { color:#172B4D; font-size:1.15rem; font-weight:750; }
.topbar-subtitle { color:#718096; font-size:.78rem; margin-top:.18rem; }
.topbar-actions { display:flex; align-items:center; gap:.55rem; }
.header-avatar { width:36px;height:36px;border-radius:50%;background:#EAF2FD;color:#2878E5;
  display:grid;place-items:center;font-weight:750;font-size:.72rem;border:1px solid #DCE7F5; }
.st-key-header-date { width:100%; min-width:300px; }
.st-key-header-controls { padding-top:26px; }
.st-key-header-date div[data-testid="stDateInput"] { min-width:300px; width:100%; }
.st-key-header-date [data-testid="stDateInputField"] {
  min-width:300px; background-color:#FFFFFF !important; color:#172B4D !important;
  border:1px solid #D5E0EC !important; border-radius:7px;
}
.st-key-header-date [data-testid="stDateInputField"] [role="spinbutton"] {
  color:#172B4D !important;
}
.st-key-header-date [data-testid="stDateInputField"] span { color:#718096 !important; }
.st-key-header-refresh { width:100%; min-width:105px; }
.st-key-header-refresh [data-testid="stButton"] button {
  width:100%; min-width:105px; min-height:42px; white-space:nowrap;
  border:1px solid #D5E0EC; border-radius:7px;
  background-color:#FFFFFF !important; color:#172B4D !important; font-weight:650;
  box-shadow:0 2px 6px rgba(16,42,67,.05);
}
.st-key-header-refresh [data-testid="stButton"] button:hover {
  color:#2878E5 !important; border-color:#2878E5; background-color:#F5F9FF !important;
}

.welcome-row { margin:.15rem 0 .8rem; }
.eyebrow { color:#2878E5;font-size:.68rem;font-weight:800;letter-spacing:.12em;margin-bottom:.25rem; }
.welcome-title { color:#172B4D;font-size:1.65rem;line-height:1.15;margin:0;font-weight:760; }
.welcome-subtitle { color:#718096;font-size:.86rem;margin:.35rem 0 0; }

.kpi-card { background:#FFFFFF;border:1px solid #E5ECF4;border-radius:9px;
  min-height:126px;padding:1rem 1.05rem;box-shadow:0 5px 20px rgba(16,42,67,.055); }
.kpi-card-head { display:flex;align-items:center;gap:.58rem; }
.kpi-icon { width:30px;height:30px;border-radius:7px;display:grid;place-items:center;font-size:.82rem;font-weight:800; }
.kpi-label { color:#718096;font-size:.76rem;font-weight:650;text-transform:none; }
.kpi-value { color:#172B4D;font-size:1.48rem;font-weight:780;margin-top:.55rem;line-height:1.1; }
.kpi-delta { color:#16A36A;font-size:.72rem;margin-top:.48rem; }

.section-header { display:flex;justify-content:space-between;align-items:end;margin:.55rem 0 .65rem; }
.section-header h2 { color:#172B4D;font-size:.98rem;margin:0;font-weight:750; }
.section-header p { color:#718096;font-size:.76rem;margin:.18rem 0 0; }

.insight-card { background:#FFFFFF;border:1px solid #E5ECF4;border-left:4px solid #2878E5;
  border-radius:9px;padding:.85rem 1rem;margin:.55rem 0;box-shadow:0 3px 14px rgba(16,42,67,.035); }
.insight-card.green { border-left-color:#16A36A; }
.insight-card.orange { border-left-color:#E9A23B; }
.insight-category { color:#2878E5;font-size:.68rem;font-weight:800;text-transform:uppercase;letter-spacing:.08em; }
.insight-card.green .insight-category { color:#16A36A; }
.insight-card.orange .insight-category { color:#C68429; }
.insight-card h3 { color:#172B4D;font-size:.88rem;margin:.25rem 0 .45rem; }
.insight-card p { color:#718096;font-size:.78rem;margin:.22rem 0; }
.insight-card p strong { color:#172B4D; }

h1,h2,h3,h4 { color:#172B4D; }
.stTabs [data-baseweb="tab"] { height:43px;color:#718096; }
.stTabs [aria-selected="true"] { color:#2878E5;border-bottom:3px solid #2878E5; }
[data-testid="stDataFrame"], [data-testid="stTable"] { border:1px solid #E5ECF4;border-radius:9px;overflow:hidden; }
div[data-testid="stPlotlyChart"] {
  background:#FFFFFF;
  border:1px solid #E5ECF4;
  border-radius:14px;
  padding:7px;
  overflow:hidden;
  box-shadow:0 6px 20px rgba(16,42,67,.055);
}
div[data-testid="stPlotlyChart"] > div { border-radius:10px;overflow:hidden; }
[data-testid="stExpander"] { background:#FFFFFF;border:1px solid #E5ECF4;border-radius:8px; }
[data-testid="stExpander"] summary { color:#172B4D !important; }
.stAlert { border-radius:8px; }

@media (max-width: 900px) {
  .block-container { padding:4.5rem .75rem 2.5rem .75rem; }
  .topbar { align-items:flex-start; }
  .st-key-header-controls { padding-top:0; }
  .st-key-header-date, .st-key-header-date div[data-testid="stDateInput"],
  .st-key-header-date [data-testid="stDateInputField"] { min-width:0; }
  .st-key-header-refresh, .st-key-header-refresh [data-testid="stButton"] button { min-width:0; }
}
</style>
""", unsafe_allow_html=True)


if DATA_FILE.is_file():
    data_source = str(DATA_FILE)
else:
    st.header("Load your sales data")
    st.caption(
        "Upload the Excel workbook to explore your sales dashboard. "
        "The workbook is processed in memory and is not added to the repository."
    )
    uploaded_file = st.file_uploader(
        "Sales workbook",
        type=["xlsx"],
        key="sales-workbook-upload",
        help="Choose the Fact Sales Excel workbook (.xlsx).",
    )
    if uploaded_file is None:
        st.info("Upload an Excel workbook to open the dashboard.")
        st.stop()
    data_source = uploaded_file.getvalue()

try:
    df = load_sales(data_source)
except (BadZipFile, OSError, ValueError) as error:
    st.error(f"Could not load the sales workbook: {error}")
    st.stop()

with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">ES</div>'
        '<div class="brand-name">Elkhalil Silver</div></div>',
        unsafe_allow_html=True,
    )
    def options(column):
        return sorted(df[column].dropna().astype(str).unique().tolist())

    page = st.radio(
        "Analytics",
        [
            "Executive Overview",
            "Statistical Profiling",
            "Revenue & Sales",
            "Profitability",
            "Product Performance",
            "Branch Performance",
            "Correlation",
            "Anomaly Detection",
            "Pareto & ABC",
            "Data Explorer",
        ],
        label_visibility="collapsed",
    )
    with st.expander("Global Filters", expanded=False):
        branches = st.multiselect("Branch", options("branch_name"), default=options("branch_name"))
        categories = st.multiselect("Category", options("category_name"), default=options("category_name"))
        products = st.multiselect("Product", options("item_name"), default=options("item_name"))
        item_types = st.multiselect("Item type", options("item_type"), default=options("item_type"))
        statuses = st.multiselect("Transaction status", options("status"), default=["COMPLETED"])

    st.markdown(
        '<div class="profile"><div class="avatar">BI</div>'
        '<div><div class="profile-name">Analytics Dashboard</div>'
        '<div class="profile-role">Business Intelligence</div></div></div>',
        unsafe_allow_html=True,
    )

min_date = df["sale_date"].min().date()
max_date = df["sale_date"].max().date()

page_titles = {
    "Executive Overview": ("Executive Overview", "Performance, trends, and intelligence"),
    "Statistical Profiling": ("Statistical Profiling", "Distributions and descriptive metrics"),
    "Revenue & Sales": ("Revenue & Sales Intelligence", "Growth, concentration, and seasonality"),
    "Profitability": ("Profitability Analysis", "Margins, efficiency, and product mix"),
    "Product Performance": ("Product Performance", "Product rankings and sales concentration"),
    "Branch Performance": ("Branch Performance", "Branch revenue, profit, and variability"),
    "Correlation": ("Correlation Analysis", "Relationships and regression signals"),
    "Anomaly Detection": ("Anomaly Detection", "Outliers and unusual observations"),
    "Pareto & ABC": ("Pareto & ABC Analysis", "Revenue concentration and product classes"),
    "Data Explorer": ("Data Explorer", "Filtered record-level analysis"),
}
current_title, current_subtitle = page_titles[page]

header_left, header_right = st.columns([.8, 1])
with header_left:
    st.markdown(
        f'<div class="topbar"><div><div class="topbar-title">{current_title}</div>'
        f'<div class="topbar-subtitle">{current_subtitle}</div></div></div>',
        unsafe_allow_html=True,
    )
with header_right:
    with st.container(key="header-controls"):
        date_col, refresh_col = st.columns([3, 1.15])
        with date_col:
            with st.container(key="header-date"):
                date_range = st.date_input(
                    "Date range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                    label_visibility="collapsed",
                    width="stretch",
                )
        with refresh_col:
            with st.container(key="header-refresh"):
                if st.button("Refresh", help="Refresh dashboard", width="stretch"):
                    st.cache_data.clear()
                    st.rerun()

filtered = df.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
    filtered = filtered[
        (filtered["sale_date"].dt.date >= start)
        & (filtered["sale_date"].dt.date <= end)
    ]
if branches:
    filtered = filtered[filtered["branch_name"].isin(branches)]
if categories:
    filtered = filtered[filtered["category_name"].isin(categories)]
if products:
    filtered = filtered[filtered["item_name"].isin(products)]
if item_types:
    filtered = filtered[filtered["item_type"].isin(item_types)]
if statuses:
    filtered = filtered[filtered["status"].isin(statuses)]

trans = transaction_table(filtered)

with st.container(key="page-content"):
    if page == "Executive Overview":
        overview(filtered, trans)
    elif page == "Statistical Profiling":
        profiling(filtered)
    elif page == "Revenue & Sales":
        revenue_intelligence(filtered, trans)
    elif page == "Profitability":
        profitability(filtered, trans)
    elif page == "Product Performance":
        product_intelligence(filtered)
    elif page == "Branch Performance":
        branch_intelligence(filtered, trans)
    elif page == "Correlation":
        relationships(filtered)
    elif page == "Anomaly Detection":
        anomalies(filtered)
    elif page == "Pareto & ABC":
        pareto_abc(filtered)
    elif page == "Data Explorer":
        data_explorer(filtered)
