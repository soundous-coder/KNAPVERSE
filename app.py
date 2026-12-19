import math
import textwrap
import time
from html import escape

import pandas as pd
import plotly.express as px
import streamlit as st

MAX_ITEMS = 20  # la force brute est en O(2^n * n)

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="KNAPVERSE | Knapsack Optimizer",
    page_icon="🎒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# 2. DESIGN AND CSS
# =========================================================

st.markdown(
    textwrap.dedent("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    .stApp {
        background:
            radial-gradient(ellipse at 10% 0%, #29134D 0%, transparent 40%),
            linear-gradient(135deg, #100B20, #100D25 60%, #17102F);
        color: #FFFFFF;
        font-family: 'Inter', sans-serif;
    }

    [data-testid="stSidebar"] {
        background: #17102B !important;
        border-right: 1px solid #38265C !important;
        min-width: 300px !important;
        max-width: 300px !important;
        transform: none !important;
        visibility: visible !important;
    }

    [data-testid="stSidebar"][aria-expanded="false"] {
        margin-left: 0 !important;
        transform: none !important;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF;
    }

    [data-testid="stSidebarCollapseButton"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebarHeader"] {
        display: none !important;
    }

    /* Supprime la bande noire en haut */
    header,
    [data-testid="stHeader"],
    [data-testid="stAppHeader"],
    [data-testid="stDecoration"] {
        display: none !important;
    }

    /* Barre latérale fixe : pas de défilement interne */
    [data-testid="stSidebar"] {
        position: sticky !important;
        top: 0 !important;
        height: 100vh !important;
    }

    [data-testid="stSidebarContent"],
    [data-testid="stSidebarUserContent"] {
        overflow: hidden !important;
    }

    [data-testid="stSidebarUserContent"] {
        padding-top: 1rem !important;
        padding-bottom: 0.5rem !important;
    }

    [data-testid="stSidebar"] hr {
        margin: 0.6rem 0 !important;
    }

    [data-testid="stSidebar"] h1 {
        font-size: 26px !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }

    h1, h2, h3, p, label {
        color: #FFFFFF;
    }

    .hero {
        padding: 42px;
        border-radius: 24px;
        background: linear-gradient(120deg, #29164B, #402078, #251447);
        border: 1px solid #6745A0;
        box-shadow: 0 12px 40px rgba(0,0,0,.25);
        animation: appear .8s ease;
    }

    .hero h1 {
        font-size: 48px;
        font-weight: 800;
        margin-bottom: 10px;
        background: linear-gradient(90deg, #FFFFFF, #C8A8FF, #70E4F0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero p {
        color: #D6C8EB;
        font-size: 16px;
        line-height: 1.8;
    }

    .eyebrow {
        color: #70E4F0;
        font-size: 12px;
        font-weight: 800;
        letter-spacing: 3px;
    }

    .section-title {
        color: #D0B5FF;
        border-left: 4px solid #70E4F0;
        padding-left: 12px;
        font-weight: 800;
        font-size: 23px;
        margin-top: 22px;
        margin-bottom: 14px;
    }

    .method-card {
        background: linear-gradient(145deg, #25183E, #1B1430);
        border: 1px solid #4A3470;
        border-radius: 18px;
        padding: 22px;
        min-height: 145px;
        transition: all .3s ease;
        animation: appear .7s ease;
    }

    .method-card:hover {
        transform: translateY(-5px);
        border-color: #70E4F0;
        box-shadow: 0 10px 30px rgba(124,58,237,.2);
    }

    .method-card--square {
        aspect-ratio: 1 / 1;
        min-height: 0 !important;
        padding: 16px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        text-align: center;
    }

    .method-card--square .method-icon {
        font-size: 24px;
    }

    .method-card--square .method-name {
        font-size: 14px;
        margin-top: 8px;
    }

    .method-card--square .method-desc {
        font-size: 12px;
        margin-top: 6px;
        line-height: 1.4;
    }

    .method-icon {
        font-size: 28px;
    }

    .method-name {
        color: white;
        font-size: 16px;
        font-weight: 700;
        margin-top: 10px;
    }

    .method-desc {
        color: #B9A8D2;
        font-size: 13px;
        margin-top: 7px;
        line-height: 1.6;
    }

    .optimal-card {
        background: linear-gradient(120deg, #3B2069, #241641);
        border: 1px solid #B18AFF;
        border-radius: 18px;
        padding: 25px;
        animation: glow 3s infinite;
    }

    .optimal-card h2 {
        color: #70E4F0;
    }

    .optimal-card p {
        color: #E8DDF8;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(145deg, #2A1A49, #1D1532);
        border: 1px solid #6745A0;
        padding: 18px;
        border-radius: 16px;
        transition: .3s ease;
    }

    div[data-testid="stMetric"]:hover {
        border-color: #B18AFF;
        transform: translateY(-3px);
    }

    div[data-testid="stMetricLabel"] {
        color: #C7A9FF;
    }

    div[data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    .stButton > button {
        background: linear-gradient(100deg, #713BEB, #9D5CFF);
        color: white;
        border: 1px solid #A77AFF;
        border-radius: 12px;
        min-height: 48px;
        font-weight: 800;
        transition: all .3s ease;
    }

    .stButton > button:hover {
        background: linear-gradient(100deg, #8954FF, #B078FF);
        border-color: #D4B7FF;
        transform: translateY(-2px);
        box-shadow: 0 7px 20px rgba(124,58,237,.3);
    }

    .stSelectbox div[data-baseweb="select"],
    .stNumberInput input {
        background-color: #24183D;
        color: white;
        border-radius: 10px;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #49336C;
        border-radius: 12px;
    }

    .stAlert {
        border-radius: 12px;
    }

    hr {
        border: none !important;
        height: 1px !important;
        background: linear-gradient(90deg, #70E4F0, #6745A0, transparent) !important;
    }

    .result-card {
        height: 340px;
        box-sizing: border-box;
        overflow-y: auto;
        background: linear-gradient(145deg, #25183E, #1B1430);
        border: 1px solid #4A3470;
        border-top: 3px solid #70E4F0;
        border-radius: 18px;
        padding: 20px;
        animation: appear .7s ease;
    }

    .result-label {
        color: #C7A9FF;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
        margin-top: 14px;
    }

    .result-value {
        color: #70E4F0;
        font-size: 38px;
        font-weight: 800;
        line-height: 1.1;
    }

    .result-badge {
        display: inline-block;
        margin: 8px 0 12px 0;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
        color: #B9A8D2;
        border: 1px solid #4A3470;
    }

    .result-badge--ok {
        color: #70E4F0;
        border-color: #70E4F0;
        background: rgba(112,228,240,.08);
    }

    .result-line {
        color: #D6C8EB;
        font-size: 13px;
        line-height: 1.7;
    }

    [data-testid="stSidebar"] .team-box {
        margin-top: 10px;
        padding: 12px 14px;
        border-radius: 18px;
        text-align: center;
        background: linear-gradient(145deg, #2A1A49, #1B1430);
        border: 1px solid #70E4F0;
        box-shadow: 0 0 22px rgba(112,228,240,.18);
    }

    [data-testid="stSidebar"] .team-title {
        color: #70E4F0;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 3px;
    }

    [data-testid="stSidebar"] .team-line {
        height: 2px;
        margin: 12px auto 14px auto;
        width: 70%;
        border-radius: 2px;
        background: linear-gradient(90deg, transparent, #70E4F0, #9D5CFF, transparent);
    }

    [data-testid="stSidebar"] .team-member {
        color: #FFFFFF;
        font-size: 14px;
        font-weight: 600;
        padding: 4px 0;
    }

    [data-testid="stSidebar"] .team-dot {
        display: inline-block;
        width: 8px;
        height: 8px;
        margin-right: 10px;
        border-radius: 50%;
        background: #70E4F0;
        box-shadow: 0 0 10px #70E4F0;
        animation: twinkle 2.4s ease-in-out infinite;
    }

    [data-testid="stSidebar"] .team-stars {
        color: #70E4F0;
        font-size: 12px;
        letter-spacing: 4px;
        margin-top: 12px;
        opacity: .8;
    }

    @keyframes twinkle {
        0%, 100% { opacity: .35; transform: scale(.8); }
        50% { opacity: 1; transform: scale(1.2); }
    }

    [data-testid="stToolbar"],
    #MainMenu,
    footer {
        visibility: hidden;
    }

    @keyframes appear {
        from {
            opacity: 0;
            transform: translateY(15px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes glow {
        0%, 100% {
            box-shadow: 0 0 8px rgba(177,138,255,.1);
        }
        50% {
            box-shadow: 0 0 24px rgba(177,138,255,.4);
        }
    }
    </style>
    """),
    unsafe_allow_html=True,
)


def ratio(item):
    return item["value"] / item["weight"] if item["weight"] > 0 else 0.0


# =========================================================
# 3. ALGORITHM 1: BRUTE FORCE
# =========================================================

def brute_force(items, capacity):
    n = len(items)
    weights = [item["weight"] for item in items]
    values = [item["value"] for item in items]

    best_value = 0
    best_mask = 0

    for mask in range(1 << n):
        total_weight = 0
        total_value = 0

        for i in range(n):
            if mask & (1 << i):
                total_weight += weights[i]
                total_value += values[i]

        if total_weight <= capacity and total_value > best_value:
            best_value = total_value
            best_mask = mask

    best_selection = [i for i in range(n) if best_mask & (1 << i)]
    return best_selection, best_value


# =========================================================
# 4. ALGORITHM 2: GREEDY
# =========================================================

def greedy(items, capacity):
    order = sorted(
        range(len(items)),
        key=lambda i: ratio(items[i]),
        reverse=True,
    )

    selected = []
    total_weight = 0
    total_value = 0

    for i in order:
        weight = items[i]["weight"]
        value = items[i]["value"]

        if total_weight + weight <= capacity:
            selected.append(i)
            total_weight += weight
            total_value += value

    return sorted(selected), total_value


# =========================================================
# 5. ALGORITHM 3: DYNAMIC PROGRAMMING
# =========================================================

def dynamic_programming(items, capacity):
    n = len(items)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        weight = items[i - 1]["weight"]
        value = items[i - 1]["value"]

        for w in range(capacity + 1):
            if weight <= w:
                dp[i][w] = max(dp[i - 1][w], value + dp[i - 1][w - weight])
            else:
                dp[i][w] = dp[i - 1][w]

    selected = []
    w = capacity

    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(i - 1)
            w -= items[i - 1]["weight"]

    selected.reverse()
    return selected, dp[n][capacity], dp


# =========================================================
# 6. ALGORITHM 4: BRANCH AND BOUND
# =========================================================

def branch_and_bound(items, capacity):
    order = sorted(
        range(len(items)),
        key=lambda i: ratio(items[i]),
        reverse=True,
    )

    sorted_items = [items[i] for i in order]
    n = len(items)

    best_value = 0
    best_selection = []

    def upper_bound(index, current_weight, current_value):
        if current_weight > capacity:
            return 0

        bound = current_value
        remaining = capacity - current_weight

        for j in range(index, n):
            item = sorted_items[j]

            if item["weight"] <= remaining:
                remaining -= item["weight"]
                bound += item["value"]
            else:
                if item["weight"] > 0:
                    bound += item["value"] * remaining / item["weight"]
                break

        return bound

    def search(index, weight, value, selected):
        nonlocal best_value, best_selection

        if weight <= capacity and value > best_value:
            best_value = value
            best_selection = selected.copy()

        if index == n:
            return

        if upper_bound(index, weight, value) <= best_value:
            return

        item = sorted_items[index]

        if weight + item["weight"] <= capacity:
            search(
                index + 1,
                weight + item["weight"],
                value + item["value"],
                selected + [order[index]],
            )

        search(index + 1, weight, value, selected)

    search(0, 0, 0, [])
    return sorted(best_selection), best_value


# =========================================================
# 7. NAVIGATION AND SESSION STATE
# =========================================================

if "page" not in st.session_state:
    st.session_state["page"] = "Home"

page = st.session_state["page"]

st.sidebar.markdown(
    textwrap.dedent("""
    <h1 style="color:#C6A3FF;">✦ KNAPVERSE</h1>
    <p style="color:#BBA8D6;font-size:12px;">
    LICENCE 3 · RECHERCHE OPÉRATIONNELLE
    </p>
    """),
    unsafe_allow_html=True,
)

st.sidebar.divider()

st.sidebar.markdown(
    textwrap.dedent("""
    **PROJECT INFORMATION**

    - Formation: Licence 3
    - Field: Applied Mathematics
    - Speciality: Operations Research
    """)
)

st.sidebar.markdown(
    textwrap.dedent("""
    <div class="team-box">
        <div class="team-title">✦ PROJECT TEAM ✦</div>
        <div class="team-line"></div>
        <div class="team-member"><span class="team-dot"></span>Talis Soundous</div>
        <div class="team-member"><span class="team-dot"></span>Tabet Aya Anaïs</div>
        <div class="team-member"><span class="team-dot"></span>Kabene Lina</div>
        <div class="team-member"><span class="team-dot"></span>Zerrouki Maria</div>
        <div class="team-stars">✧ · ✦ · ✧ · ✦ · ✧</div>
    </div>
    """),
    unsafe_allow_html=True,
)

st.sidebar.divider()

st.sidebar.markdown(
    textwrap.dedent("""
    **USTHB**

    Academic Project

    KNAPVERSE · 2026
    """)
)

st.sidebar.caption("Optimization and Decision Support")


# =========================================================
# 8. HOME PAGE
# =========================================================

if page == "Home":
    st.markdown(
        textwrap.dedent("""
        <div class="hero">
            <div class="eyebrow">USTHB · FACULTY OF MATHEMATICS</div>
            <h1>KNAPVERSE</h1>
            <p style="font-size:21px;font-weight:700;">0/1 KNAPSACK PROBLEM</p>
        </div>
        """),
        unsafe_allow_html=True,
    )

    st.write("")
    st.markdown('<div class="section-title">Project Presentation</div>', unsafe_allow_html=True)

    st.markdown(
        textwrap.dedent("""
        <div class="method-card">
            <h3>The 0/1 Knapsack Problem</h3>
            <p>
            The 0/1 Knapsack Problem is a combinatorial
            optimization problem. We are given a set of
            items, each having a weight and a value.
            The objective is to choose a subset of items
            that maximizes the total value without
            exceeding the capacity of the knapsack.
            </p>
            <p>
            Each item has only two possible choices:
            selected (1) or not selected (0).
            An item cannot be divided.
            </p>
        </div>
        """),
        unsafe_allow_html=True,
    )

    st.write("")
    st.markdown('<div class="section-title">Mathematical Formulation</div>', unsafe_allow_html=True)

    formula_col, where_col = st.columns([1.15, 1], gap="large")

    with formula_col:
        st.latex(r"\max Z = \sum_{i=1}^{n} v_i x_i")
        st.latex(r"\text{Subject to: } \sum_{i=1}^{n} w_i x_i \leq W")
        st.latex(r"x_i \in \{0,1\},\quad i=1,\ldots,n")

    with where_col:
        st.markdown(
            textwrap.dedent("""
            <div class="method-card">
                <p><b>Where:</b></p>
                <p>• n: Number of available items.</p>
                <p>• vᵢ: Value of item i.</p>
                <p>• wᵢ: Weight of item i.</p>
                <p>• W: Maximum knapsack capacity.</p>
                <p>• xᵢ: Decision variable (0 or 1).</p>
            </div>
            """),
            unsafe_allow_html=True,
        )

    st.write("")
    st.markdown('<div class="section-title">Four Optimization Methods</div>', unsafe_allow_html=True)

    methods = [
        ("🔍", "Brute Force", "Examines all possible combinations to find an exact solution."),
        ("⚡", "Greedy", "Selects items according to their value-to-weight ratio."),
        ("📊", "Dynamic Programming", "Uses a table of subproblems to obtain an optimal solution."),
        ("🌳", "Branch and Bound", "Explores a search tree and eliminates unpromising branches."),
    ]

    cols = st.columns(4, gap="medium")
    for i, (icon, name, description) in enumerate(methods):
        with cols[i]:
            st.markdown(
                textwrap.dedent(f"""
                <div class="method-card method-card--square">
                    <div class="method-icon">{icon}</div>
                    <div class="method-name">{name}</div>
                    <div class="method-desc">{description}</div>
                </div>
                """),
                unsafe_allow_html=True,
            )

    st.write("")
    st.divider()

    st.markdown(
        textwrap.dedent("""
        <div class="optimal-card">
            <h2>Ready to optimize?</h2>
            <p>
            Enter your data, run the four algorithms,
            and compare their performance.
            </p>
        </div>
        """),
        unsafe_allow_html=True,
    )

    st.write("")

    if st.button("🚀 OPEN OPTIMIZATION LAB", use_container_width=True):
        st.session_state["page"] = "Optimization Lab"
        st.rerun()


# =========================================================
# 9. OPTIMIZATION LAB
# =========================================================

elif page == "Optimization Lab":
    if st.button("← BACK TO HOME"):
        st.session_state["page"] = "Home"
        st.rerun()

    st.markdown(
        textwrap.dedent("""
        <div class="eyebrow">OPTIMIZATION WORKSPACE</div>
        <h1 style="color:#D0B5FF;">Knapsack Optimization Lab</h1>
        <p style="color:#BBA8D6;">Enter your problem and compare all four algorithms.</p>
        """),
        unsafe_allow_html=True,
    )

    st.divider()
    st.subheader("01 · Problem Configuration")

    capacity = int(
        st.number_input(
            "Knapsack Capacity (W)",
            min_value=0,
            max_value=5000,
            value=15,
            step=1,
        )
    )

    st.write("")
    st.subheader("02 · Items Database")

    default_data = pd.DataFrame({
        "Item": ["A", "B", "C", "D", "E"],
        "Weight": [9, 8, 7, 3, 5],
        "Value": [63, 48, 42, 12, 25],
    })

    edited_data = st.data_editor(
        default_data,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True,
        key="knapsack_items",
        column_config={
            "Item": st.column_config.TextColumn("Item Name", required=True),
            "Weight": st.column_config.NumberColumn("Weight", min_value=1, step=1, required=True),
            "Value": st.column_config.NumberColumn("Value", min_value=0, step=1, required=True),
        },
    )

    st.caption("Add, edit or delete items. All four algorithms will use the same data.")
    st.write("")

    if st.button("✦ RUN ALL FOUR ALGORITHMS", use_container_width=True):
        try:
            if edited_data.empty:
                raise ValueError("Please add at least one item.")
            if len(edited_data) > MAX_ITEMS:
                raise ValueError(
                    f"Please use {MAX_ITEMS} items or fewer for this academic comparison."
                )

            items = []
            for _, row in edited_data.iterrows():
                if pd.isna(row["Item"]):
                    raise ValueError("Every item needs a name.")
                name = str(row["Item"]).strip()
                if not name:
                    raise ValueError("Every item needs a name.")
                if pd.isna(row["Weight"]) or pd.isna(row["Value"]):
                    raise ValueError("Complete all weight and value fields.")

                weight_number = float(row["Weight"])
                value_number = float(row["Value"])

                if not math.isfinite(weight_number) or not math.isfinite(value_number):
                    raise ValueError("Enter valid numeric values.")
                if not weight_number.is_integer():
                    raise ValueError("Weights must be whole numbers.")
                if not value_number.is_integer():
                    raise ValueError("Values must be whole numbers.")

                weight = int(weight_number)
                value = int(value_number)

                if weight <= 0:
                    raise ValueError("Weights must be greater than zero.")
                if value < 0:
                    raise ValueError("Values cannot be negative.")

                items.append({"name": name, "weight": weight, "value": value})

            results = {}

            start = time.perf_counter()
            bf_selected, bf_value = brute_force(items, capacity)
            results["Brute Force"] = {
                "selected": bf_selected,
                "value": bf_value,
                "time": time.perf_counter() - start,
            }

            start = time.perf_counter()
            gr_selected, gr_value = greedy(items, capacity)
            results["Greedy"] = {
                "selected": gr_selected,
                "value": gr_value,
                "time": time.perf_counter() - start,
            }

            start = time.perf_counter()
            dp_selected, dp_value, dp_table = dynamic_programming(items, capacity)
            results["Dynamic Programming"] = {
                "selected": dp_selected,
                "value": dp_value,
                "time": time.perf_counter() - start,
            }

            start = time.perf_counter()
            bb_selected, bb_value = branch_and_bound(items, capacity)
            results["Branch and Bound"] = {
                "selected": bb_selected,
                "value": bb_value,
                "time": time.perf_counter() - start,
            }

            st.session_state["results"] = results
            st.session_state["items"] = items
            st.session_state["capacity"] = capacity
            st.session_state["optimal_value"] = dp_value
            st.session_state["dp_table"] = dp_table

            st.balloons()

        except (ValueError, TypeError, KeyError, OverflowError) as error:
            st.error(str(error))

    # =====================================================
    # 10. DISPLAY RESULTS
    # =====================================================

    if "results" in st.session_state:
        results = st.session_state["results"]
        items = st.session_state["items"]
        capacity_result = st.session_state["capacity"]
        optimal_value = st.session_state["optimal_value"]
        dp_table = st.session_state["dp_table"]

        st.divider()

        st.markdown(
            textwrap.dedent("""
            <div class="eyebrow">ANALYSIS COMPLETE</div>
            <h1 style="color:#D0B5FF;">Algorithm Performance</h1>
            """),
            unsafe_allow_html=True,
        )

        st.markdown(
            textwrap.dedent(f"""
            <div class="optimal-card">
                <div class="eyebrow">OPTIMAL SOLUTION</div>
                <h2 style="font-size:44px;">{optimal_value}</h2>
                <p>Maximum achievable value for capacity {capacity_result}.</p>
            </div>
            """),
            unsafe_allow_html=True,
        )

        st.write("")
        st.subheader("03 · Individual Algorithm Results")

        names = ["Brute Force", "Greedy", "Dynamic Programming", "Branch and Bound"]
        icons = ["🔍", "⚡", "📊", "🌳"]

        cols = st.columns(4)

        for i, name in enumerate(names):
            result = results[name]
            selected_items = [items[k]["name"] for k in result["selected"]]
            selected_weight = sum(items[k]["weight"] for k in result["selected"])
            is_optimal = result["value"] == optimal_value

            badge = (
                '<div class="result-badge result-badge--ok">🏆 Optimal solution</div>'
                if is_optimal
                else '<div class="result-badge">Not optimal</div>'
            )
            items_text = escape(", ".join(selected_items)) if selected_items else "None"
            total_value = result["value"]
            time_text = f"{result['time']:.8f}"
            icon = icons[i]

            with cols[i]:
                st.markdown(
                    textwrap.dedent(f"""
                    <div class="result-card">
                        <div class="method-icon">{icon}</div>
                        <div class="method-name">{name}</div>
                        <div class="result-label">TOTAL VALUE</div>
                        <div class="result-value">{total_value}</div>
                        {badge}
                        <div class="result-line"><b>Items:</b> {items_text}</div>
                        <div class="result-line"><b>Weight:</b> {selected_weight}/{capacity_result}</div>
                        <div class="result-line"><b>Time:</b> {time_text} sec</div>
                    </div>
                    """),
                    unsafe_allow_html=True,
                )

        st.divider()
        st.subheader("04 · Comparison Table")

        comparison_rows = []

        for name in names:
            result = results[name]
            selected_items = [items[k]["name"] for k in result["selected"]]
            selected_weight = sum(items[k]["weight"] for k in result["selected"])

            gap = (
                (optimal_value - result["value"]) / optimal_value * 100
                if optimal_value > 0
                else 0
            )

            comparison_rows.append({
                "Algorithm": name,
                "Total Value": result["value"],
                "Total Weight": selected_weight,
                "Selected Items": ", ".join(selected_items) or "None",
                "Execution Time (sec)": result["time"],
                "Optimality Gap (%)": round(gap, 2),
                "Optimal?": "Yes" if result["value"] == optimal_value else "No",
            })

        comparison_df = pd.DataFrame(comparison_rows)

        st.dataframe(
            comparison_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Execution Time (sec)": st.column_config.NumberColumn(format="%.8f"),
                "Optimality Gap (%)": st.column_config.NumberColumn(format="%.2f%%"),
            },
        )

        st.divider()
        st.subheader("05 · Value Comparison")

        max_value = max(1, int(comparison_df["Total Value"].max()))
        tick_step = 1 if max_value <= 30 else max(1, math.ceil(max_value / 10))

        fig = px.bar(
            comparison_df,
            x="Algorithm",
            y="Total Value",
            text="Total Value",
            color="Algorithm",
            color_discrete_sequence=["#9D5CFF", "#70E4F0", "#B18AFF", "#6745A0"],
            title="Comparison of Algorithm Results",
        )

        fig.update_traces(textposition="outside", textfont_size=16, cliponaxis=False)

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white", family="Inter"),
            yaxis=dict(
                title="Total Value",
                tickmode="linear",
                tick0=0,
                dtick=tick_step,
                range=[0, max_value * 1.20],
                showgrid=True,
                gridcolor="#49336C",
            ),
            xaxis=dict(title="Algorithm"),
            showlegend=False,
            height=500,
            margin=dict(t=80, b=70, l=50, r=30),
        )

        st.plotly_chart(fig, use_container_width=True)

        st.info(
            "Optimality Gap measures how far an algorithm's "
            "value is below the exact optimal value. "
            "A gap of 0% means that the algorithm reached "
            "an optimal solution."
        )

        st.divider()

        with st.expander("📊 View Dynamic Programming Table"):
            table_df = pd.DataFrame(
                dp_table,
                columns=[f"Capacity {w}" for w in range(capacity_result + 1)],
            )
            table_df.index = ["No items"] + [item["name"] for item in items]
            st.dataframe(table_df, use_container_width=True)

        st.divider()
        st.subheader("06 · Final Conclusion")

        optimal_algorithms = [
            name for name in names if results[name]["value"] == optimal_value
        ]

        st.success(
            "The optimal value is "
            + str(optimal_value)
            + ". The following methods reached it: "
            + ", ".join(optimal_algorithms)
            + "."
        )

        st.caption(
            "Execution times are machine-dependent. "
            "Very small runtimes may be affected by measurement overhead."
        )

    else:
        st.info(
            "Enter your items and click RUN ALL FOUR ALGORITHMS "
            "to see the comparison."
        )


# =========================================================
# END OF KNAPVERSE
# =========================================================