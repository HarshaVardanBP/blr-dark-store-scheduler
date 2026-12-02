"""
Bengaluru Quick-Commerce Dark Store Scheduling & SLA Optimization App
=====================================================================
Editorial Theme: Warm Ivory (#FAF6F0) | Deep Editorial Blue (#16324F) | Coral Orange (#E85D3F)

Integrates ALL FOUR project datasets:
  1. Bengaluru_Quick_Commerce_Orders.csv       (Raw Demand, Cancellations & Store Profiles)
  2. Bengaluru_DarkStore_Extracted_Times.csv   (Internal Pick, Pack & Store Queue Times)
  3. External_Data.xlsx                        (Weather, Distance, Transit Time & Promised SLA)
  4. Bengaluru_SLA_Breach_Categorization.xlsx  (Root-Cause Delay Genres & Control Scopes)
"""

import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# ==============================================================================
# COLOR PALETTE — WARM IVORY / DEEP EDITORIAL BLUE / CORAL ORANGE
# ==============================================================================
PALETTE = {
    "ivory": "#FAF6F0",          # Main canvas background
    "linen": "#F3ECE1",          # Sidebar background
    "card": "#FFFDF9",           # Elevated card / chart surface
    "border": "#E4D9C8",         # Soft warm editorial divider
    "grid": "#EAE2D6",           # Subtle chart gridlines
    "blue_deep": "#16324F",      # Primary ink, headers, hero series
    "blue_mid": "#3B6E9C",       # Secondary blue series
    "blue_soft": "#7DA4C4",      # Supporting light editorial blue
    "coral": "#E85D3F",          # Primary interactive accent & breach focus
    "coral_dark": "#C9482C",     # Coral hover state
    "coral_tint": "#FDECE7",     # Soft coral highlight tint
    "amber": "#E69F38",          # Warm amber (queue wait / Johnson's)
    "sage": "#257A6E",           # Editorial teal-sage (on-time / rescued)
    "slate": "#5B6E82",          # Muted editorial body / captions
    "muted": "#8B99A8",          # Baseline neutral (FCFS)
}

# ==============================================================================
# PAGE CONFIGURATION
# ==============================================================================
st.set_page_config(
    page_title="BLR Dark Store Scheduling & SLA Optimizer",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==============================================================================
# CUSTOM EDITORIAL CSS STYLING
# ==============================================================================
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,600;6..72,700&display=swap');

    /* --- Base Canvas & Typography --- */
    html, body, [class*="css"] {{
        font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: {PALETTE["blue_deep"]};
    }}

    .stApp {{
        background-color: {PALETTE["ivory"]};
        color: {PALETTE["blue_deep"]};
    }}

    /* Top header bar blends seamlessly into Warm Ivory */
    header[data-testid="stHeader"] {{
        background-color: {PALETTE["ivory"]};
        border-bottom: 1px solid {PALETTE["border"]};
    }}

    /* Hide Deploy button & footer for a clean presentation look */
    .stDeployButton,
    .stAppDeployButton,
    [data-testid="stDeployButton"],
    [data-testid="stAppDeployButton"],
    footer {{
        display: none !important;
        visibility: hidden !important;
    }}

    /* Generous top spacing so the top header bar never clips the kicker line */
    .block-container,
    [data-testid="stMainBlockContainer"] {{
        padding-top: 4.5rem !important;
        padding-bottom: 3rem !important;
        max-width: 1380px;
    }}

    /* --- Editorial Hero Header --- */
    .editorial-kicker {{
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        text-transform: uppercase;
        color: {PALETTE["coral"]};
        margin-top: 0.25rem;
        margin-bottom: 0.35rem;
        line-height: 1.4;
    }}
    .editorial-title {{
        font-family: 'Newsreader', Georgia, serif;
        font-size: 2.45rem;
        font-weight: 700;
        line-height: 1.15;
        color: {PALETTE["blue_deep"]};
        margin: 0 0 0.55rem 0;
        letter-spacing: -0.015em;
    }}
    .editorial-subtitle {{
        font-size: 0.96rem;
        color: {PALETTE["slate"]};
        margin-bottom: 1.25rem;
    }}
    .editorial-pill {{
        display: inline-block;
        background-color: {PALETTE["linen"]};
        border: 1px solid {PALETTE["border"]};
        color: {PALETTE["blue_deep"]};
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-right: 0.35rem;
        margin-bottom: 0.3rem;
    }}
    .editorial-pill-coral {{
        display: inline-block;
        background-color: {PALETTE["coral_tint"]};
        border: 1px solid #F7C7BA;
        color: {PALETTE["coral_dark"]};
        padding: 0.18rem 0.65rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-right: 0.35rem;
        margin-bottom: 0.3rem;
    }}

    /* Headings */
    h1, h2, h3, h4 {{
        color: {PALETTE["blue_deep"]} !important;
    }}
    h2, h3 {{
        font-family: 'Newsreader', Georgia, serif !important;
        letter-spacing: -0.01em;
    }}

    /* --- Sidebar Styling --- */
    section[data-testid="stSidebar"] {{
        background-color: {PALETTE["linen"]};
        border-right: 1px solid {PALETTE["border"]};
    }}
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h4 {{
        color: {PALETTE["blue_deep"]};
    }}
    section[data-testid="stSidebar"] .stCaption,
    section[data-testid="stSidebar"] small {{
        color: {PALETTE["slate"]} !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: {PALETTE["border"]};
    }}

    /* Sidebar Selectbox, Multiselect & Expander surfaces */
    section[data-testid="stSidebar"] [data-baseweb="select"] > div,
    section[data-testid="stSidebar"] [data-testid="stExpander"] {{
        background-color: {PALETTE["card"]};
        border-color: {PALETTE["border"]};
        border-radius: 8px;
    }}

    /* Multiselect Tags -> Coral Orange with crisp white text */
    section[data-testid="stSidebar"] span[data-baseweb="tag"],
    span[data-baseweb="tag"] {{
        background-color: {PALETTE["coral"]} !important;
        color: #FFFFFF !important;
        border-radius: 6px !important;
        font-weight: 600 !important;
    }}
    section[data-testid="stSidebar"] span[data-baseweb="tag"] *,
    span[data-baseweb="tag"] * {{
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
    }}

    /* Sliders & Radio Buttons -> Coral Orange */
    div[data-testid="stSlider"] div[role="slider"] {{
        background-color: {PALETTE["coral"]} !important;
        border: 2px solid #FFFFFF !important;
        box-shadow: 0 1px 4px rgba(22, 50, 79, 0.25);
    }}
    div[data-testid="stSlider"] [data-testid="stSliderTickBarMin"],
    div[data-testid="stSlider"] [data-testid="stSliderTickBarMax"] {{
        color: {PALETTE["slate"]} !important;
    }}
    div[data-baseweb="slider"] > div > div > div {{
        background-color: {PALETTE["coral"]} !important;
    }}
    div[data-testid="stRadio"] input:checked + div {{
        border-color: {PALETTE["coral"]} !important;
    }}
    div[role="radiogroup"] label[data-baseweb="radio"] > div:first-child {{
        border-color: {PALETTE["blue_mid"]} !important;
    }}
    input[type="radio"], input[type="checkbox"] {{
        accent-color: {PALETTE["coral"]} !important;
    }}

    /* --- Tabs Styling --- */
    button[data-baseweb="tab"] {{
        color: {PALETTE["slate"]} !important;
        font-weight: 600 !important;
        font-size: 0.94rem !important;
        padding: 0.6rem 1rem !important;
        background-color: transparent !important;
    }}
    button[data-baseweb="tab"]:hover {{
        color: {PALETTE["blue_deep"]} !important;
    }}
    button[data-baseweb="tab"][aria-selected="true"] {{
        color: {PALETTE["coral"]} !important;
        border-bottom-color: {PALETTE["coral"]} !important;
    }}
    div[data-baseweb="tab-highlight"] {{
        background-color: {PALETTE["coral"]} !important;
        height: 3px !important;
    }}
    div[data-baseweb="tab-border"] {{
        background-color: {PALETTE["border"]} !important;
    }}

    /* --- KPI Metric Cards --- */
    div[data-testid="stMetric"] {{
        background-color: {PALETTE["card"]};
        border: 1px solid {PALETTE["border"]};
        border-top: 3.5px solid {PALETTE["blue_deep"]};
        border-radius: 10px;
        padding: 1rem 1.15rem;
        box-shadow: 0 2px 8px rgba(22, 50, 79, 0.04);
    }}
    /* Highlight the first KPI card with Coral Orange top accent */
    div[data-testid="column"]:first-child div[data-testid="stMetric"],
    div[data-testid="stColumn"]:first-child div[data-testid="stMetric"] {{
        border-top-color: {PALETTE["coral"]};
    }}
    div[data-testid="stMetricLabel"] p {{
        font-size: 0.80rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: {PALETTE["slate"]} !important;
    }}
    div[data-testid="stMetricValue"] {{
        font-family: 'Newsreader', Georgia, serif;
        font-size: 2.05rem !important;
        font-weight: 700 !important;
        color: {PALETTE["blue_deep"]} !important;
    }}

    /* --- Buttons & Download Buttons --- */
    .stDownloadButton > button, .stButton > button {{
        background-color: {PALETTE["blue_deep"]} !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        padding: 0.5rem 1.1rem !important;
        transition: background-color 0.2s ease;
    }}
    .stDownloadButton > button:hover, .stButton > button:hover {{
        background-color: {PALETTE["coral"]} !important;
        color: #FFFFFF !important;
    }}

    /* --- Dataframes, Expanders & Info Boxes --- */
    div[data-testid="stDataFrame"] {{
        background-color: {PALETTE["card"]};
        border: 1px solid {PALETTE["border"]};
        border-radius: 10px;
        padding: 4px;
    }}
    div[data-testid="stExpander"] {{
        background-color: {PALETTE["card"]};
        border: 1px solid {PALETTE["border"]};
        border-radius: 10px;
    }}
    div[data-testid="stAlert"] {{
        background-color: {PALETTE["linen"]};
        border-left: 4px solid {PALETTE["blue_deep"]};
        color: {PALETTE["blue_deep"]};
        border-radius: 8px;
    }}
    hr {{
        border-color: {PALETTE["border"]} !important;
    }}

    /* Chart containers */
    div[data-testid="stPlotlyChart"] {{
        background-color: {PALETTE["card"]};
        border: 1px solid {PALETTE["border"]};
        border-radius: 12px;
        padding: 0.6rem 0.6rem 0.2rem 0.6rem;
        box-shadow: 0 2px 10px rgba(22, 50, 79, 0.04);
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def apply_editorial_layout(fig, title=None, height=420):
    """Apply consistent Warm Ivory / Deep Editorial Blue / Coral styling to all Plotly figures."""
    layout_kwargs = dict(
        template="plotly_white",
        paper_bgcolor=PALETTE["card"],
        plot_bgcolor=PALETTE["card"],
        font=dict(family="DM Sans, sans-serif", color=PALETTE["blue_deep"], size=12),
        height=height,
        hoverlabel=dict(
            bgcolor=PALETTE["blue_deep"],
            font_size=12,
            font_family="DM Sans, sans-serif",
            font_color="#FFFFFF",
        ),
        xaxis=dict(
            gridcolor=PALETTE["grid"],
            linecolor=PALETTE["border"],
            zerolinecolor=PALETTE["border"],
            tickfont=dict(color=PALETTE["blue_deep"]),
            title_font=dict(color=PALETTE["blue_deep"], size=12),
        ),
        yaxis=dict(
            gridcolor=PALETTE["grid"],
            linecolor=PALETTE["border"],
            zerolinecolor=PALETTE["border"],
            tickfont=dict(color=PALETTE["blue_deep"]),
            title_font=dict(color=PALETTE["blue_deep"], size=12),
        ),
    )
    if title is not None:
        layout_kwargs["title"] = dict(
            text=title,
            font=dict(family="Newsreader, Georgia, serif", size=17, color=PALETTE["blue_deep"]),
            x=0.01,
            xanchor="left",
        )
    fig.update_layout(**layout_kwargs)
    return fig


# ==============================================================================
# 1. DATA LOADING & INTEGRATION (ALL FOUR DATASETS)
# ==============================================================================
DEFAULT_FILES = {
    "raw": "Bengaluru_Quick_Commerce_Orders.csv",
    "internal": "Bengaluru_DarkStore_Extracted_Times.csv",
    "external": "External_Data.xlsx",
    "sla_cat": "Bengaluru_SLA_Breach_Categorization.xlsx",
}


@st.cache_data(show_spinner="Integrating all 4 Bengaluru quick-commerce datasets...")
def load_all_four_datasets(raw_src, internal_src, external_src, sla_cat_src):
    raw_df = pd.read_csv(raw_src)
    internal_df = pd.read_csv(internal_src)
    external_df = pd.read_excel(external_src, sheet_name="External Delivery Data")
    sla_cat_df = pd.read_excel(sla_cat_src, sheet_name="Categorized SLA Breaches")
    try:
        rules_df = pd.read_excel(sla_cat_src, sheet_name="Classification Rules", skiprows=3)
        rules_df = rules_df.dropna(how="all").iloc[:, 1:]
        if "Priority" in rules_df.columns:
            rules_df = rules_df[pd.to_numeric(rules_df["Priority"], errors="coerce").notna()].copy()
    except Exception:
        rules_df = pd.DataFrame()

    master = (
        internal_df[[
            "order_id", "order_datetime", "store_id", "order_hour", "day_of_week",
            "items_count", "n_categories", "has_fresh_items", "items_out_of_stock",
            "basket_category", "pick_time_mins", "pack_time_mins",
            "dark_store_total_mins", "queue_rider_wait_mins",
            "actual_delivery_minutes", "is_late",
        ]]
        .merge(
            raw_df[[
                "order_id", "area_type", "primary_category", "order_status",
                "total_paid", "customer_rating",
            ]],
            on="order_id",
            how="left",
        )
        .merge(
            external_df[[
                "Order ID", "Peak Hour", "Weather", "Distance (km)",
                "Est. Speed (km/h)", "Rider Transit Time (mins)", "Promised SLA (mins)",
            ]],
            left_on="order_id",
            right_on="Order ID",
            how="inner",
        )
        .drop(columns=["Order ID"])
        .merge(
            sla_cat_df[[
                "Order ID", "Primary Delay Genre",
                "Secondary Contributing Factor", "Control Scope", "Customer Complaint",
            ]],
            left_on="order_id",
            right_on="Order ID",
            how="left",
        )
        .drop(columns=["Order ID"])
    )

    master["Primary Delay Genre"] = master["Primary Delay Genre"].fillna("On-Time (No Breach)")
    master["Secondary Contributing Factor"] = master["Secondary Contributing Factor"].fillna("None")
    master["Control Scope"] = master["Control Scope"].fillna("On-Time")
    master["Customer Complaint"] = master["Customer Complaint"].fillna("None Logged")

    master["dt"] = pd.to_datetime(
        master["order_datetime"], format="%d-%m-%Y %H:%M", errors="coerce"
    )
    if master["dt"].isna().mean() > 0.5:
        master["dt"] = pd.to_datetime(master["order_datetime"], errors="coerce")

    master = master.sort_values(["store_id", "dt"]).reset_index(drop=True)

    master["internal_deadline_mins"] = master["Promised SLA (mins)"] - master["Rider Transit Time (mins)"]
    master["total_work_mins"] = master["pick_time_mins"] + master["pack_time_mins"]
    master["slack_mins"] = master["internal_deadline_mins"] - master["total_work_mins"]

    return raw_df, internal_df, external_df, sla_cat_df, rules_df, master


# ==============================================================================
# 2. DISCRETE-EVENT TWO-STAGE FLOW-SHOP SIMULATOR (k PICKERS -> m PACKERS)
# ==============================================================================
def simulate_flow_shop(pick_t, pack_t, transit_t, promised_t, n_pickers=2, n_packers=1):
    n = len(pick_t)
    picker_free = np.zeros(n_pickers)
    packer_free = np.zeros(n_packers)

    pick_s, pick_e = np.empty(n), np.empty(n)
    pack_s, pack_e = np.empty(n), np.empty(n)
    picker_ids, packer_ids = np.empty(n, dtype=int), np.empty(n, dtype=int)

    for i in range(n):
        p_idx = int(np.argmin(picker_free))
        ps = picker_free[p_idx]
        pe = ps + pick_t[i]
        picker_free[p_idx] = pe

        k_idx = int(np.argmin(packer_free))
        ks = pe if pe > packer_free[k_idx] else packer_free[k_idx]
        ke = ks + pack_t[i]
        packer_free[k_idx] = ke

        pick_s[i], pick_e[i] = ps, pe
        pack_s[i], pack_e[i] = ks, ke
        picker_ids[i], packer_ids[i] = p_idx + 1, k_idx + 1

    wait_t = pick_s + (pack_s - pick_e)
    sim_deliv = pack_e + transit_t
    sim_late = (sim_deliv > promised_t).astype(int)
    tardiness = np.maximum(0.0, sim_deliv - promised_t)
    return pick_s, pick_e, pack_s, pack_e, wait_t, sim_deliv, sim_late, tardiness, picker_ids, packer_ids


# ==============================================================================
# 3. FOUR SCHEDULING POLICIES (FCFS, JOHNSON'S RULE, SPT, HYBRID SLA-AWARE)
# ==============================================================================
def sequence_batch(policy, pick_t, pack_t, transit_t, promised_t, n_pickers=2, n_packers=1):
    idx = np.arange(len(pick_t))
    total_w = pick_t + pack_t
    deadline = promised_t - transit_t
    slack = deadline - total_w

    if policy == "FCFS":
        return idx

    elif policy == "Johnsons":
        eff_p1 = pick_t / n_pickers
        eff_p2 = pack_t / n_packers
        g1 = idx[eff_p1 <= eff_p2]
        g2 = idx[eff_p1 > eff_p2]
        g1 = g1[np.argsort(eff_p1[g1], kind="mergesort")]
        g2 = g2[np.argsort(-eff_p2[g2], kind="mergesort")]
        return np.concatenate([g1, g2])

    elif policy == "SPT":
        return idx[np.lexsort((pick_t, total_w))]

    elif policy == "Hybrid_SLA":
        imp = idx[slack <= 0]
        cand = idx[slack > 0]
        cand = cand[np.lexsort((total_w[cand], deadline[cand]))]

        accepted, deferred = [], []
        for c in cand:
            accepted.append(c)
            acc = np.array(accepted, dtype=int)
            _, _, _, _, _, _, s_late, _, _, _ = simulate_flow_shop(
                pick_t[acc], pack_t[acc], transit_t[acc], promised_t[acc], n_pickers, n_packers
            )
            if s_late.sum() > 0:
                worst_pos = int(np.argmax(total_w[acc]))
                deferred.append(accepted.pop(worst_pos))

        def_arr = np.array(deferred, dtype=int)
        if len(def_arr) > 0:
            def_arr = def_arr[np.argsort(total_w[def_arr], kind="mergesort")]
        if len(imp) > 0:
            imp = imp[np.argsort(total_w[imp], kind="mergesort")]

        parts = [np.array(accepted, dtype=int), def_arr, imp]
        return np.concatenate([p for p in parts if len(p) > 0])

    raise ValueError(f"Unknown policy: {policy}")


@st.cache_data(show_spinner="Running discrete-event scheduling simulation...")
def run_benchmark(
    filtered_df,
    batch_size=8,
    n_pickers=2,
    n_packers=1,
    rain_buffer=0.0,
    heavy_rain_buffer=0.0,
):
    policies = ["FCFS", "Johnsons", "SPT", "Hybrid_SLA"]
    results = {p: [] for p in policies}
    makespans = {p: [] for p in policies}
    packer_util = {p: [] for p in policies}

    sim_df = filtered_df.copy()
    sim_df["effective_sla"] = sim_df["Promised SLA (mins)"].astype(float)
    if rain_buffer > 0:
        sim_df.loc[sim_df["Weather"] == "Rain", "effective_sla"] += rain_buffer
    if heavy_rain_buffer > 0:
        sim_df.loc[sim_df["Weather"] == "Heavy Rain", "effective_sla"] += heavy_rain_buffer

    for store_id, sdf in sim_df.groupby("store_id"):
        n_b = len(sdf) // batch_size
        if n_b == 0:
            continue
        sdf = sdf.iloc[: n_b * batch_size].reset_index(drop=True)
        pt_all = sdf["pick_time_mins"].values
        kt_all = sdf["pack_time_mins"].values
        tt_all = sdf["Rider Transit Time (mins)"].values
        pr_all = sdf["effective_sla"].values

        for b_i in range(n_b):
            s, e = b_i * batch_size, (b_i + 1) * batch_size
            pt, kt, tt, pr = pt_all[s:e], kt_all[s:e], tt_all[s:e], pr_all[s:e]
            b_slice = sdf.iloc[s:e]

            for p in policies:
                order_idx = sequence_batch(p, pt, kt, tt, pr, n_pickers, n_packers)
                _, _, _, ke, wt, sd, sl, td, _, _ = simulate_flow_shop(
                    pt[order_idx], kt[order_idx], tt[order_idx], pr[order_idx],
                    n_pickers, n_packers,
                )
                ms = ke.max()
                makespans[p].append(ms)
                packer_util[p].append(kt.sum() / (ms * n_packers) * 100.0)

                inv = np.argsort(order_idx)
                results[p].append(pd.DataFrame({
                    "order_id": b_slice["order_id"].values,
                    "store_id": store_id,
                    "basket_category": b_slice["basket_category"].values,
                    "weather": b_slice["Weather"].values,
                    "orig_late": b_slice["is_late"].values,
                    "Primary Delay Genre": b_slice["Primary Delay Genre"].values,
                    "Control Scope": b_slice["Control Scope"].values,
                    "wait_mins": wt[inv],
                    "flow_mins": ke[inv],
                    "sim_delivery": sd[inv],
                    "sim_late": sl[inv],
                    "tardiness": td[inv],
                }))

    if not results["FCFS"]:
        return pd.DataFrame(), pd.DataFrame(), {}

    policy_dfs = {p: pd.concat(results[p], ignore_index=True) for p in policies}

    summary = []
    for p in policies:
        pdf = policy_dfs[p]
        sm = pdf[pdf["basket_category"] == "Small (1-3)"]
        md = pdf[pdf["basket_category"] == "Medium (4-7)"]
        lg = pdf[pdf["basket_category"] == "Large (8+)"]
        summary.append({
            "Policy": p,
            "Makespan (mins)": round(float(np.mean(makespans[p])), 2),
            "Packer Util (%)": round(float(np.mean(packer_util[p])), 2),
            "Avg Queue Wait (mins)": round(float(pdf["wait_mins"].mean()), 2),
            "Avg Store Flow (mins)": round(float(pdf["flow_mins"].mean()), 2),
            "Overall SLA Breach (%)": round(float(pdf["sim_late"].mean() * 100), 2),
            "Small-Basket Breach (%)": round(float(sm["sim_late"].mean() * 100), 2) if len(sm) else 0.0,
            "Medium-Basket Breach (%)": round(float(md["sim_late"].mean() * 100), 2) if len(md) else 0.0,
            "Large-Basket Breach (%)": round(float(lg["sim_late"].mean() * 100), 2) if len(lg) else 0.0,
            "Avg Tardiness (mins)": round(float(pdf["tardiness"].mean()), 2),
            "Total Breached Orders": int(pdf["sim_late"].sum()),
        })
    bench_df = pd.DataFrame(summary)

    fcfs_df, hyb_df = policy_dfs["FCFS"], policy_dfs["Hybrid_SLA"]
    mask = fcfs_df["orig_late"] == 1
    if mask.sum() > 0:
        comp = pd.DataFrame({
            "Control Scope": fcfs_df.loc[mask, "Control Scope"],
            "Primary Delay Genre": fcfs_df.loc[mask, "Primary Delay Genre"],
            "FCFS_Late": fcfs_df.loc[mask, "sim_late"],
            "SPT_Late": policy_dfs["SPT"].loc[mask, "sim_late"],
            "Hybrid_Late": hyb_df.loc[mask, "sim_late"],
        })
        recovery_df = comp.groupby(["Control Scope", "Primary Delay Genre"]).agg(
            Historical_Breaches=("FCFS_Late", "count"),
            FCFS_Sim_Late=("FCFS_Late", "sum"),
            SPT_Sim_Late=("SPT_Late", "sum"),
            Hybrid_Sim_Late=("Hybrid_Late", "sum"),
        ).reset_index()
        recovery_df["Rescued_vs_FCFS_%"] = (
            (recovery_df["FCFS_Sim_Late"] - recovery_df["Hybrid_Sim_Late"])
            / recovery_df["FCFS_Sim_Late"].replace(0, np.nan)
            * 100
        ).round(1)
        recovery_df = recovery_df.sort_values("Historical_Breaches", ascending=False)
    else:
        recovery_df = pd.DataFrame()

    return bench_df, recovery_df, policy_dfs


def build_batch_schedule(batch_df, policy, n_pickers=2, n_packers=1, rain_buf=0.0, heavy_buf=0.0):
    b = batch_df.copy().reset_index(drop=True)
    b["effective_sla"] = b["Promised SLA (mins)"].astype(float)
    b.loc[b["Weather"] == "Rain", "effective_sla"] += rain_buf
    b.loc[b["Weather"] == "Heavy Rain", "effective_sla"] += heavy_buf
    b["eff_deadline"] = b["effective_sla"] - b["Rider Transit Time (mins)"]

    pt = b["pick_time_mins"].values
    kt = b["pack_time_mins"].values
    tt = b["Rider Transit Time (mins)"].values
    pr = b["effective_sla"].values

    idx = sequence_batch(policy, pt, kt, tt, pr, n_pickers, n_packers)
    ps, pe, ks, ke, wt, sd, sl, td, pid, kid = simulate_flow_shop(
        pt[idx], kt[idx], tt[idx], pr[idx], n_pickers, n_packers
    )
    out = b.iloc[idx].copy().reset_index(drop=True)
    out["seq_pos"] = np.arange(1, len(out) + 1)
    out["pick_s"], out["pick_e"] = ps, pe
    out["pack_s"], out["pack_e"] = ks, ke
    out["pack_queue"] = ks - pe
    out["total_wait"] = wt
    out["sim_deliv"] = sd
    out["sim_late"] = sl
    out["tardiness"] = td
    out["picker_id"], out["packer_id"] = pid, kid
    return out


def plot_interactive_gantt(gdf, title):
    fig = go.Figure()
    labels = [
        f"#{r['seq_pos']} | {r['order_id'][-4:]} ({int(r['items_count'])} items, {r['Weather']})"
        for _, r in gdf.iterrows()
    ]

    # Stage 1: Picking (Deep Editorial Blue / Medium Editorial Blue)
    fig.add_trace(go.Bar(
        y=labels,
        x=gdf["pick_e"] - gdf["pick_s"],
        base=gdf["pick_s"],
        orientation="h",
        name="Stage 1: Picking",
        marker_color=[
            PALETTE["blue_deep"] if p % 2 == 1 else PALETTE["blue_mid"]
            for p in gdf["picker_id"]
        ],
        customdata=np.stack([gdf["picker_id"], gdf["pick_time_mins"], gdf["items_count"]], axis=-1),
        hovertemplate="<b>%{y}</b><br>Picker %{customdata[0]}<br>Pick Time: %{customdata[1]:.2f} min<br>Items: %{customdata[2]}<extra></extra>",
    ))

    # Packing Queue Wait (Warm Amber hatched)
    fig.add_trace(go.Bar(
        y=labels,
        x=gdf["pack_queue"],
        base=gdf["pick_e"],
        orientation="h",
        name="Packing Queue Wait",
        marker_color=PALETTE["amber"],
        marker_pattern_shape="/",
        hovertemplate="<b>%{y}</b><br>Packing Queue Wait: %{x:.2f} min<extra></extra>",
    ))

    # Stage 2: Packing & Dispatch (Editorial Sage = On-Time, Coral Orange = Late)
    pack_colors = [
        PALETTE["coral"] if late == 1 else PALETTE["sage"]
        for late in gdf["sim_late"]
    ]
    status_text = [
        f"{'LATE' if r['sim_late'] == 1 else 'ON-TIME'} ({r['sim_deliv']:.1f}m / {r['effective_sla']:.0f}m)"
        for _, r in gdf.iterrows()
    ]
    fig.add_trace(go.Bar(
        y=labels,
        x=gdf["pack_e"] - gdf["pack_s"],
        base=gdf["pack_s"],
        orientation="h",
        name="Stage 2: Pack (Sage=OK, Coral=Late)",
        marker_color=pack_colors,
        text=status_text,
        textposition="outside",
        textfont=dict(color=PALETTE["blue_deep"], size=11),
        hovertemplate="<b>%{y}</b><br>Pack Time: %{x:.2f} min<br>Total Sim Delivery: %{text}<extra></extra>",
    ))

    # Internal Dispatch Deadline Markers
    fig.add_trace(go.Scatter(
        x=gdf["eff_deadline"].clip(lower=0),
        y=labels,
        mode="markers",
        name="Internal Deadline (d_i)",
        marker=dict(symbol="line-ns-open", size=18, line=dict(width=2.5, color=PALETTE["blue_deep"])),
        hovertemplate="<b>%{y}</b><br>Internal Deadline d_i: %{x:.2f} min<extra></extra>",
    ))

    breaches = int(gdf["sim_late"].sum())
    avg_w = gdf["total_wait"].mean()
    ms = gdf["pack_e"].max()

    apply_editorial_layout(
        fig,
        title=f"{title}  •  Breaches: {breaches}/{len(gdf)}  •  Avg Wait: {avg_w:.2f}m  •  Makespan: {ms:.2f}m",
        height=max(380, 46 * len(gdf) + 130),
    )
    fig.update_layout(
        barmode="overlay",
        xaxis_title="Elapsed Time Inside Dark Store (Minutes)",
        yaxis=dict(autorange="reversed", gridcolor=PALETTE["grid"]),
        margin=dict(l=12, r=145, t=78, b=45),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
        xaxis=dict(
            range=[0, max(ms * 1.42, gdf["eff_deadline"].max() * 1.12, 10)],
            gridcolor=PALETTE["grid"],
        ),
    )
    return fig


# ==============================================================================
# SIDEBAR: DATA SOURCES & SIMULATION CONTROLS
# ==============================================================================
st.sidebar.markdown(
    f"""
    <div style="margin-bottom: 0.9rem;">
        <div style="font-size:0.72rem; font-weight:700; letter-spacing:0.13em; text-transform:uppercase; color:{PALETTE['coral']};">
            Control Desk
        </div>
        <div style="font-family:'Newsreader', Georgia, serif; font-size:1.55rem; font-weight:700; color:{PALETTE['blue_deep']}; line-height:1.2;">
            Dark Store Controls
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar.expander("📂 Dataset Sources (All 4 Files)", expanded=False):
    st.caption("Auto-loads from project folder if present, or upload files below:")
    up_raw = st.file_uploader("1. Raw Demand CSV", type=["csv"], key="raw")
    up_int = st.file_uploader("2. Extracted Internal CSV", type=["csv"], key="int")
    up_ext = st.file_uploader("3. External Data XLSX", type=["xlsx"], key="ext")
    up_sla = st.file_uploader("4. SLA Categorization XLSX", type=["xlsx"], key="sla")

sources = {
    "raw": up_raw if up_raw is not None else DEFAULT_FILES["raw"],
    "internal": up_int if up_int is not None else DEFAULT_FILES["internal"],
    "external": up_ext if up_ext is not None else DEFAULT_FILES["external"],
    "sla_cat": up_sla if up_sla is not None else DEFAULT_FILES["sla_cat"],
}

missing = [
    k for k, v in sources.items() if isinstance(v, str) and not os.path.exists(v)
]
if missing:
    st.error(
        f"Missing dataset file(s): {', '.join(DEFAULT_FILES[k] for k in missing)}. "
        "Place all 4 files in the same folder as `app.py` or upload them in the sidebar."
    )
    st.stop()

raw_df, internal_df, external_df, sla_cat_df, rules_df, master = load_all_four_datasets(
    sources["raw"], sources["internal"], sources["external"], sources["sla_cat"]
)

st.sidebar.subheader("1. Operational Filters")
store_options = ["All Bengaluru Stores"] + sorted(master["store_id"].unique().tolist())
selected_store = st.sidebar.selectbox("Dark Store", store_options, index=0)

weather_options = sorted(master["Weather"].dropna().unique().tolist())
selected_weather = st.sidebar.multiselect(
    "Weather Conditions", weather_options, default=weather_options
)

peak_filter = st.sidebar.radio("Time Window", ["All Hours", "Peak Only", "Off-Peak Only"], horizontal=True)

st.sidebar.subheader("2. Floor Capacity & Micro-Batch")
n_pickers = st.sidebar.slider("Pickers (Stage 1 — M1)", min_value=1, max_value=5, value=2)
n_packers = st.sidebar.slider("Packers (Stage 2 — M2)", min_value=1, max_value=3, value=1)
batch_size = st.sidebar.slider("Rolling Micro-Batch Size (Orders)", min_value=6, max_value=16, value=8)

st.sidebar.subheader("3. Dynamic Weather SLA Buffer")
st.sidebar.caption("Simulate adding proactive ETA buffers during rain:")
rain_buffer = st.sidebar.slider("Rain ETA Buffer (+mins)", 0.0, 6.0, 0.0, step=0.5)
heavy_rain_buffer = st.sidebar.slider("Heavy Rain ETA Buffer (+mins)", 0.0, 10.0, 0.0, step=0.5)

# Apply filters
filtered = master[master["Weather"].isin(selected_weather)].copy()
if selected_store != "All Bengaluru Stores":
    filtered = filtered[filtered["store_id"] == selected_store]
if peak_filter == "Peak Only":
    filtered = filtered[filtered["Peak Hour"] == "Peak"]
elif peak_filter == "Off-Peak Only":
    filtered = filtered[filtered["Peak Hour"] == "Off-Peak"]

if len(filtered) < batch_size:
    st.warning("Too few orders match the selected filters for the chosen batch size. Broaden your filters.")
    st.stop()

bench_df, recovery_df, policy_dfs = run_benchmark(
    filtered, batch_size, n_pickers, n_packers, rain_buffer, heavy_rain_buffer
)

# ==============================================================================
# EDITORIAL HERO HEADER
# ==============================================================================
picker_lbl = f"{n_pickers} Picker{'s' if n_pickers > 1 else ''}"
packer_lbl = f"{n_packers} Packer{'s' if n_packers > 1 else ''}"

st.markdown(
    f"""
    <div class="editorial-kicker">Operations Management • Weather-Aware Two-Stage Flow-Shop</div>
    <div class="editorial-title">Bengaluru Dark Store Scheduling &amp; SLA Model</div>
    <div class="editorial-subtitle">
        <span class="editorial-pill-coral">F2 Lane: {picker_lbl} → {packer_lbl}</span>
        <span class="editorial-pill">Scope: {selected_store}</span>
        <span class="editorial-pill">Batch Size: {batch_size} Orders</span>
        <span class="editorial-pill">Filtered Orders: {len(filtered):,}</span>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4 = st.tabs([
    "4-Policy Benchmark & KPIs",
    "Live Batch Gantt (Before vs. After)",
    "Root-Cause Breach Recovery",
    "4-Dataset Integration Overview",
])

# ==============================================================================
# TAB 1: 4-POLICY SCHEDULING BENCHMARK
# ==============================================================================
with tab1:
    fcfs_row = bench_df[bench_df["Policy"] == "FCFS"].iloc[0]
    hyb_row = bench_df[bench_df["Policy"] == "Hybrid_SLA"].iloc[0]

    breach_drop = hyb_row["Overall SLA Breach (%)"] - fcfs_row["Overall SLA Breach (%)"]
    small_drop = hyb_row["Small-Basket Breach (%)"] - fcfs_row["Small-Basket Breach (%)"]
    rescued_orders = int(fcfs_row["Total Breached Orders"] - hyb_row["Total Breached Orders"])
    tard_drop = hyb_row["Avg Tardiness (mins)"] - fcfs_row["Avg Tardiness (mins)"]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(
        "Hybrid SLA Breach Rate",
        f"{hyb_row['Overall SLA Breach (%)']:.2f}%",
        f"{breach_drop:+.2f} pts vs FCFS",
        delta_color="inverse" if abs(breach_drop) >= 0.005 else "off",
    )
    c2.metric(
        "Orders Rescued from Breach",
        f"{rescued_orders:,}",
        f"of {int(fcfs_row['Total Breached Orders']):,} FCFS late",
    )
    c3.metric(
        "Small-Basket Breach Rate",
        f"{hyb_row['Small-Basket Breach (%)']:.2f}%",
        f"{small_drop:+.2f} pts vs FCFS",
        delta_color="inverse" if abs(small_drop) >= 0.005 else "off",
    )
    c4.metric(
        "Avg Tardiness (mins)",
        f"{hyb_row['Avg Tardiness (mins)']:.2f}m",
        f"{tard_drop:+.2f}m vs FCFS" if abs(tard_drop) >= 0.005 else "No change vs FCFS",
        delta_color="inverse" if abs(tard_drop) >= 0.005 else "off",
    )

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1.25, 1])

    with col_left:
        chart_df = bench_df.melt(
            id_vars="Policy",
            value_vars=[
                "Overall SLA Breach (%)",
                "Small-Basket Breach (%)",
                "Large-Basket Breach (%)",
            ],
            var_name="Metric",
            value_name="Breach Rate (%)",
        )
        max_bar = max(float(chart_df["Breach Rate (%)"].max()), 5.0)
        fig_bench = px.bar(
            chart_df,
            x="Policy",
            y="Breach Rate (%)",
            color="Metric",
            barmode="group",
            text_auto=".1f",
            color_discrete_sequence=[
                PALETTE["blue_deep"],
                PALETTE["blue_soft"],
                PALETTE["coral"],
            ],
        )
        fig_bench.update_traces(
            textposition="outside",
            textfont=dict(color=PALETTE["blue_deep"], size=11),
            cliponaxis=False,
        )
        apply_editorial_layout(
            fig_bench,
            title="SLA Breach Rate by Basket Size Across Policies",
            height=430,
        )
        fig_bench.update_layout(
            yaxis=dict(range=[0, max_bar * 1.18], gridcolor=PALETTE["grid"]),
            legend=dict(orientation="h", y=-0.22, x=0, title=""),
            margin=dict(l=20, r=20, t=58, b=70),
        )
        st.plotly_chart(fig_bench, width="stretch")

    with col_right:
        x_min, x_max = bench_df["Avg Queue Wait (mins)"].min(), bench_df["Avg Queue Wait (mins)"].max()
        y_min, y_max = bench_df["Overall SLA Breach (%)"].min(), bench_df["Overall SLA Breach (%)"].max()
        x_pad = max((x_max - x_min) * 0.22, 0.15)
        y_pad = max((y_max - y_min) * 0.26, 1.5)

        fig_tradeoff = px.scatter(
            bench_df,
            x="Avg Queue Wait (mins)",
            y="Overall SLA Breach (%)",
            size="Packer Util (%)",
            color="Policy",
            text="Policy",
            size_max=28,
            color_discrete_map={
                "FCFS": PALETTE["muted"],
                "Johnsons": PALETTE["amber"],
                "SPT": PALETTE["blue_mid"],
                "Hybrid_SLA": PALETTE["coral"],
            },
        )
        fig_tradeoff.update_traces(
            textposition="top center",
            textfont=dict(color=PALETTE["blue_deep"], size=11.5),
            marker=dict(line=dict(width=2, color=PALETTE["blue_deep"]), opacity=0.92),
        )
        apply_editorial_layout(
            fig_tradeoff,
            title="Efficiency Frontier: Queue Wait vs. SLA Breach",
            height=430,
        )
        fig_tradeoff.update_layout(
            showlegend=False,
            xaxis=dict(range=[max(0, x_min - x_pad), x_max + x_pad], gridcolor=PALETTE["grid"]),
            yaxis=dict(range=[max(0, y_min - y_pad), y_max + y_pad], gridcolor=PALETTE["grid"]),
            margin=dict(l=20, r=25, t=58, b=50),
        )
        st.plotly_chart(fig_tradeoff, width="stretch")

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
    st.subheader("Full Quantitative Benchmark Table")
    st.dataframe(bench_df, width="stretch", hide_index=True)

    st.download_button(
        label="Download Benchmark Results (CSV)",
        data=bench_df.to_csv(index=False).encode("utf-8"),
        file_name="Scheduling_Benchmark_Results.csv",
        mime="text/csv",
    )

# ==============================================================================
# TAB 2: LIVE MICRO-BATCH GANTT VISUALIZER
# ==============================================================================
with tab2:
    st.subheader("Interactive Floor-Level Gantt Chart (Before vs. After Resequencing)")
    g_col1, g_col2, g_col3 = st.columns([1, 1, 1])

    g_stores = sorted(filtered["store_id"].unique().tolist())
    g_store = g_col1.selectbox("Inspect Dark Store", g_stores, index=0, key="gantt_store")
    store_slice = filtered[filtered["store_id"] == g_store].reset_index(drop=True)
    max_batches = max(1, len(store_slice) // batch_size)

    compare_policy = g_col2.selectbox(
        "Compare FCFS Against:",
        ["Hybrid_SLA", "SPT", "Johnsons"],
        index=0,
    )

    batch_mode = g_col3.radio("Batch Selection", ["Auto-Pick High-Impact Batch", "Manual Batch #"], horizontal=True)

    if batch_mode == "Auto-Pick High-Impact Batch":
        best_b_idx, best_gain = 0, -999
        scan_limit = min(max_batches, 250)
        for bi in range(scan_limit):
            b_cand = store_slice.iloc[bi * batch_size : (bi + 1) * batch_size]
            g_f = build_batch_schedule(b_cand, "FCFS", n_pickers, n_packers, rain_buffer, heavy_rain_buffer)
            g_o = build_batch_schedule(b_cand, compare_policy, n_pickers, n_packers, rain_buffer, heavy_rain_buffer)
            gain = int(g_f["sim_late"].sum() - g_o["sim_late"].sum())
            if gain > best_gain:
                best_gain = gain
                best_b_idx = bi
        chosen_batch_idx = best_b_idx
        st.info(
            f"Auto-selected Batch **#{chosen_batch_idx + 1}** in **{g_store}** "
            f"(reduces SLA breaches by **{best_gain} orders** under `{compare_policy}`)."
        )
    else:
        chosen_batch_idx = st.number_input(
            f"Batch Number (1 to {max_batches})", min_value=1, max_value=max_batches, value=1
        ) - 1

    batch_raw = store_slice.iloc[chosen_batch_idx * batch_size : (chosen_batch_idx + 1) * batch_size]
    g_fcfs = build_batch_schedule(batch_raw, "FCFS", n_pickers, n_packers, rain_buffer, heavy_rain_buffer)
    g_opt = build_batch_schedule(batch_raw, compare_policy, n_pickers, n_packers, rain_buffer, heavy_rain_buffer)

    st.plotly_chart(
        plot_interactive_gantt(g_fcfs, f"BEFORE — FCFS Baseline ({g_store}, Batch #{chosen_batch_idx + 1})"),
        width="stretch",
    )
    st.markdown("<div style='height: 0.7rem;'></div>", unsafe_allow_html=True)
    st.plotly_chart(
        plot_interactive_gantt(g_opt, f"AFTER — {compare_policy} Optimized ({g_store}, Batch #{chosen_batch_idx + 1})"),
        width="stretch",
    )

    with st.expander("📋 View Optimized Order-by-Order Dispatch Schedule"):
        disp_cols = [
            "seq_pos", "order_id", "items_count", "basket_category", "Weather",
            "Distance (km)", "pick_time_mins", "pack_time_mins", "pack_queue",
            "Rider Transit Time (mins)", "effective_sla", "sim_deliv", "sim_late",
            "Primary Delay Genre",
        ]
        st.dataframe(g_opt[disp_cols].round(2), width="stretch", hide_index=True)

# ==============================================================================
# TAB 3: ROOT-CAUSE BREACH RECOVERY (DATASET 4)
# ==============================================================================
with tab3:
    st.subheader("Counterfactual Breach Recovery Across Root-Cause Genres")
    st.caption("Cross-referenced directly with `Bengaluru_SLA_Breach_Categorization.xlsx` (Dataset 4).")

    if not recovery_df.empty:
        r_col1, r_col2 = st.columns([1.25, 1])

        with r_col1:
            rec_melt = recovery_df.melt(
                id_vars=["Primary Delay Genre", "Control Scope"],
                value_vars=["FCFS_Sim_Late", "SPT_Sim_Late", "Hybrid_Sim_Late"],
                var_name="Policy",
                value_name="Breached Orders",
            )
            fig_rec = px.bar(
                rec_melt,
                y="Primary Delay Genre",
                x="Breached Orders",
                color="Policy",
                barmode="group",
                orientation="h",
                color_discrete_map={
                    "FCFS_Sim_Late": PALETTE["muted"],
                    "SPT_Sim_Late": PALETTE["blue_soft"],
                    "Hybrid_Sim_Late": PALETTE["blue_deep"],
                },
            )
            apply_editorial_layout(
                fig_rec,
                title="Breaches Remaining by Delay Genre (FCFS vs. SPT vs. Hybrid)",
                height=450,
            )
            fig_rec.update_layout(
                yaxis=dict(autorange="reversed", title="", gridcolor=PALETTE["grid"]),
                legend=dict(orientation="h", y=-0.18, x=0, title=""),
                margin=dict(l=10, r=20, t=58, b=65),
            )
            st.plotly_chart(fig_rec, width="stretch")

        with r_col2:
            hist_pareto = recovery_df.sort_values("Historical_Breaches", ascending=False).copy()
            hist_pareto["Cum_%"] = (
                hist_pareto["Historical_Breaches"].cumsum() / hist_pareto["Historical_Breaches"].sum() * 100
            )
            fig_par = make_subplots(specs=[[{"secondary_y": True}]])
            fig_par.add_trace(
                go.Bar(
                    x=hist_pareto["Primary Delay Genre"],
                    y=hist_pareto["Historical_Breaches"],
                    name="Historical Breaches",
                    marker_color=PALETTE["blue_deep"],
                ),
                secondary_y=False,
            )
            fig_par.add_trace(
                go.Scatter(
                    x=hist_pareto["Primary Delay Genre"],
                    y=hist_pareto["Cum_%"],
                    name="Cumulative %",
                    mode="lines+markers",
                    line=dict(color=PALETTE["coral"], width=2.8),
                    marker=dict(size=7, color=PALETTE["coral"]),
                ),
                secondary_y=True,
            )
            apply_editorial_layout(fig_par, title="Historical Root-Cause Pareto Chart", height=450)
            fig_par.update_layout(
                xaxis_tickangle=-25,
                legend=dict(orientation="h", y=1.08, x=0),
                margin=dict(l=20, r=20, t=68, b=95),
            )
            fig_par.update_yaxes(title_text="Orders", secondary_y=False, gridcolor=PALETTE["grid"])
            fig_par.update_yaxes(title_text="Cumulative %", range=[0, 108], secondary_y=True, showgrid=False)
            st.plotly_chart(fig_par, width="stretch")

        st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)
        st.dataframe(recovery_df, width="stretch", hide_index=True)

        hyb_pdf = policy_dfs["Hybrid_SLA"]
        still_late = hyb_pdf[hyb_pdf["sim_late"] == 1]
        if len(still_late) > 0:
            st.subheader("Residual Unschedulable Breaches — Dynamic SLA Buffer Guide")
            buf_tbl = (
                still_late.groupby("weather")["tardiness"]
                .agg(
                    Residual_Breaches="count",
                    Mean_Overrun_Mins="mean",
                    Median_Overrun_Mins="median",
                    P90_Overrun_Mins=lambda s: s.quantile(0.90),
                )
                .reset_index()
                .round(2)
            )
            st.dataframe(buf_tbl, width="stretch", hide_index=True)
            st.caption(
                "Tip: Use the Dynamic Weather SLA Buffer sliders in the left sidebar "
                "(e.g., +4.5 min for Rain, +6.5 min for Heavy Rain) to test how proactive ETA buffering "
                "eliminates the remaining weather-driven breaches."
            )

        if not rules_df.empty:
            with st.expander("📖 Root-Cause Classification Rules (from Dataset 4)"):
                st.dataframe(rules_df, width="stretch", hide_index=True)
    else:
        st.info("No historical SLA breaches exist inside the current filter selection.")

# ==============================================================================
# TAB 4: 4-DATASET INTEGRATION OVERVIEW
# ==============================================================================
with tab4:
    st.subheader("End-to-End Integration of All Four Project Datasets")
    d1, d2, d3, d4 = st.columns(4)
    d1.metric("1. Raw BLR Demand CSV", f"{len(raw_df):,} rows", f"{(raw_df['order_status']=='Cancelled').sum()} cancelled")
    d2.metric("2. Internal Extracted CSV", f"{len(internal_df):,} rows", f"Avg Pick+Pack: {(internal_df['pick_time_mins']+internal_df['pack_time_mins']).mean():.2f}m")
    d3.metric("3. External Data XLSX", f"{len(external_df):,} rows", f"Avg Transit: {external_df['Rider Transit Time (mins)'].mean():.2f}m")
    d4.metric("4. SLA Categorized XLSX", f"{len(sla_cat_df):,} rows", "7 Root-Cause Genres")

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
    ov1, ov2 = st.columns(2)

    with ov1:
        status_counts = raw_df["order_status"].value_counts().reset_index()
        status_counts.columns = ["Order Status", "Orders"]
        fig_st = px.pie(
            status_counts,
            names="Order Status",
            values="Orders",
            hole=0.48,
            color_discrete_sequence=[PALETTE["blue_deep"], PALETTE["amber"], PALETTE["coral"]],
        )
        apply_editorial_layout(
            fig_st,
            title="Dataset 1 (Raw BLR Demand): Fulfillment Funnel",
            height=410,
        )
        fig_st.update_layout(legend=dict(orientation="h", y=-0.12, x=0.1))
        st.plotly_chart(fig_st, width="stretch")

    with ov2:
        store_vol = (
            master.groupby("store_id")
            .agg(
                Delivered_Orders=("order_id", "count"),
                Hist_Breach_Pct=("is_late", lambda x: round(x.mean() * 100, 1)),
                Avg_Store_Wait=("queue_rider_wait_mins", "mean"),
            )
            .reset_index()
            .round(2)
        )
        fig_sv = px.bar(
            store_vol,
            x="store_id",
            y="Delivered_Orders",
            color="Hist_Breach_Pct",
            color_continuous_scale=[PALETTE["blue_soft"], PALETTE["blue_deep"], PALETTE["coral"]],
            text="Hist_Breach_Pct",
        )
        fig_sv.update_traces(
            texttemplate="%{text}%",
            textposition="outside",
            textfont=dict(color=PALETTE["blue_deep"], size=11),
            cliponaxis=False,
        )
        apply_editorial_layout(
            fig_sv,
            title="Integrated Store Volume & Historical SLA Breach %",
            height=410,
        )
        fig_sv.update_layout(
            yaxis=dict(range=[0, store_vol["Delivered_Orders"].max() * 1.16], gridcolor=PALETTE["grid"]),
            coloraxis_colorbar=dict(title="Breach %"),
            margin=dict(l=20, r=20, t=58, b=45),
        )
        st.plotly_chart(fig_sv, width="stretch")

    with st.expander("🔍 Preview Integrated Master Data Table (First 50 Rows)"):
        st.dataframe(master.head(50), width="stretch", hide_index=True)