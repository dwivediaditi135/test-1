import streamlit as st
import pandas as pd
import altair as alt
import os

st.set_page_config(page_title="Ministry Budget Explorer", page_icon="📊", layout="wide")

st.title("📊 Ministry-Wise Budget Explorer (2014–2025)")


# ------------------------------------------
# CSV LOADING (same base logic)
# ------------------------------------------
def load_csv_safely():
    possible_names = [
        "Budget 2014-2025.csv",
        "budget 2014-2025.csv",
        "Budget_2014_2025.csv",
        "budget.csv",
        "Budget.csv"
    ]

    for name in possible_names:
        if os.path.exists(name):
            return pd.read_csv(name)

    uploaded = st.file_uploader("Upload Budget CSV", type=["csv"])
    if uploaded is not None:
        return pd.read_csv(uploaded)

    return None


df = load_csv_safely()
if df is None:
    st.error("CSV missing. Please upload.")
    st.stop()


# ------------------------------------------
# MAIN FILTERS
# ------------------------------------------
ministry_list = sorted(df["Ministry Name"].unique())
selected_ministry = st.selectbox("Select Ministry:", ministry_list)

ministry_df = df[df["Ministry Name"] == selected_ministry]


# ------------------------------------------
# KPI CARDS (New Feature)
# ------------------------------------------
colA, colB, colC = st.columns(3)

highest = ministry_df.loc[ministry_df["Total Plan & Non-Plan"].idxmax()]
lowest = ministry_df.loc[ministry_df["Total Plan & Non-Plan"].idxmin()]
avg_budget = ministry_df["Total Plan & Non-Plan"].mean()

colA.metric("📌 Highest Budget Year", highest["Year"], f"{highest['Total Plan & Non-Plan']:,}")
colB.metric("📉 Lowest Budget Year", lowest["Year"], f"{lowest['Total Plan & Non-Plan']:,}")
colC.metric("📊 Average Annual Budget", f"{avg_budget:,.2f}")


# ------------------------------------------
# DATA TABLE
# ------------------------------------------
with st.expander("📄 View Raw Data Table"):
    st.dataframe(ministry_df)


# ------------------------------------------
# MAIN CHARTS (Base Ones + Enhanced Layout)
# ------------------------------------------
st.subheader("📈 Total Expenditure Trend")

line_chart = alt.Chart(ministry_df).mark_line(point=True).encode(
    x="Year:O",
    y="Total Plan & Non-Plan:Q",
    color=alt.value("#0068c9"),
    tooltip=["Year", "Total Plan & Non-Plan"]
).properties(height=350)

st.altair_chart(line_chart, use_container_width=True)


# ------------------------------------------
# 1️⃣ PLAN vs NON-PLAN — PIE CHART (New)
# ------------------------------------------
st.subheader("🧩 Plan vs Non-Plan — Annual Breakdown (Pie Chart)")

latest_year = int(ministry_df["Year"].max())
latest_row = ministry_df[ministry_df["Year"] == latest_year].iloc[0]

pie_data = pd.DataFrame({
    "Category": ["Plan", "Non-Plan"],
    "Amount": [latest_row["Total (Plan)"], latest_row["Total (Non-Plan)"]]
})

pie_chart = alt.Chart(pie_data).mark_arc().encode(
    theta="Amount:Q",
    color="Category:N",
    tooltip=["Category", "Amount"]
).properties(width=350, height=350)

st.altair_chart(pie_chart, use_container_width=False)


# ------------------------------------------
# 2️⃣ PLAN vs NON-PLAN — BAR CHART (Base)
# ------------------------------------------
st.subheader("📊 Plan vs Non-Plan (All Years)")

plan_nonplan = ministry_df[["Year", "Total (Plan)", "Total (Non-Plan)"]]
plan_nonplan_melt = plan_nonplan.melt("Year", var_name="Type", value_name="Amount")

bar_chart = alt.Chart(plan_nonplan_melt).mark_bar().encode(
    x="Year:O",
    y="Amount:Q",
    color="Type:N",
    tooltip=["Year", "Type", "Amount"]
).properties(height=350)

st.altair_chart(bar_chart, use_container_width=True)


# ------------------------------------------
# 3️⃣ Revenue vs Capital — MULTI-LINE (Base)
# ------------------------------------------
st.subheader("💰 Revenue vs Capital Expenditure")

rev_cap = ministry_df[["Year", "Revenue (Plan)", "Capital (Plan)"]]
rev_cap_melt = rev_cap.melt("Year", var_name="Category", value_name="Value")

rev_chart = alt.Chart(rev_cap_melt).mark_line(point=True).encode(
    x="Year:O",
    y="Value:Q",
    color="Category:N",
    tooltip=["Year", "Category", "Value"]
).properties(height=350)

st.altair_chart(rev_chart, use_container_width=True)


# ------------------------------------------
# 4️⃣ HEATMAP — New Feature
# ------------------------------------------
st.subheader("🔥 Budget Heatmap (Year vs Category)")

heatmap_source = ministry_df[[
    "Year", "Total (Plan)", "Total (Non-Plan)", 
    "Revenue (Plan)", "Capital (Plan)", "Total Plan & Non-Plan"
]]

heatmap_melt = heatmap_source.melt("Year")

heatmap = alt.Chart(heatmap_melt).mark_rect().encode(
    x="Year:O",
    y="variable:N",
    color="value:Q",
    tooltip=["Year", "variable", "value"]
).properties(height=300)

st.altair_chart(heatmap, use_container_width=True)


# ------------------------------------------
# 5️⃣ EXTRA CHART SELECTOR — New Feature
# ------------------------------------------
st.subheader("📌 Additional Visualizations")

option = st.selectbox("Choose a chart:", [
    "Revenue Share Pie Chart",
    "Capital Share Pie Chart",
    "Year-over-Year % Growth",
    "None"
])

if option == "Revenue Share Pie Chart":
    revenue_pie = alt.Chart(ministry_df).mark_arc().encode(
        theta="Revenue (Plan):Q",
        color="Year:O",
        tooltip=["Year", "Revenue (Plan)"]
    )
    st.altair_chart(revenue_pie, use_container_width=True)

elif option == "Capital Share Pie Chart":
    cap_pie = alt.Chart(ministry_df).mark_arc().encode(
        theta="Capital (Plan):Q",
        color="Year:O",
        tooltip=["Year", "Capital (Plan)"]
    )
    st.altair_chart(cap_pie, use_container_width=True)

elif option == "Year-over-Year % Growth":
    st.subheader("📈 YoY Growth (%)")
    ministry_df["YoY Growth %"] = ministry_df["Total Plan & Non-Plan"].pct_change() * 100

    yoy_chart = alt.Chart(ministry_df).mark_line(point=True).encode(
        x="Year:O",
        y="YoY Growth %:Q",
        tooltip=["Year", "YoY Growth %"]
    )
    st.altair_chart(yoy_chart, use_container_width=True)
