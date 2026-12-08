import io

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from charts import (
    BLUE_COLORS,
    BLUE_SCALE,
    box_chart,
    bar_chart,
    histogram,
    layout,
    line_chart,
    scatter,
    show_chart,
)
from insights import generate_insights
from metrics import descriptive_stats, iqr_flags, zscore_flags, pareto_table, transaction_table


def metric(label, value, delta=None, icon="+", accent="#2878E5"):
    delta_html = f'<div class="kpi-delta">{delta}</div>' if delta else ""
    st.markdown(
        f'<div class="kpi-card">'
        f'<div class="kpi-card-head"><span class="kpi-icon" style="background:{accent}18;color:{accent}">{icon}</span>'
        f'<span class="kpi-label">{label}</span></div>'
        f'<div class="kpi-value">{value}</div>{delta_html}</div>',
        unsafe_allow_html=True,
    )


def section_header(title, subtitle=None):
    html = f'<div class="section-header"><div><h2>{title}</h2>'
    if subtitle:
        html += f'<p>{subtitle}</p>'
    html += "</div></div>"
    st.markdown(html, unsafe_allow_html=True)


def overview(df, trans):
    st.markdown(
        '<div class="welcome-row"><div>'
        '<div class="eyebrow">EXECUTIVE INTELLIGENCE</div>'
        '<h1 class="welcome-title">Sales Performance Overview</h1>'
        '<p class="welcome-subtitle">Monitor business performance, discover trends, and explore actionable insights.</p>'
        '</div></div>',
        unsafe_allow_html=True,
    )
    revenue = trans["total_amount"].sum()
    profit = df["profit"].sum()
    margin = profit / revenue if revenue else 0
    items_sold = df["quantity"].sum()
    transaction_count = trans["sale_id"].nunique()
    aov = revenue / transaction_count if transaction_count else 0

    c1, c2, c3 = st.columns(3)
    with c1: metric("Revenue", f"{revenue:,.2f}")
    with c2: metric("Profit", f"{profit:,.2f}", icon="+")
    with c3: metric("Profit Margin", f"{margin:.1%}", icon="%")

    c4, c5, c6 = st.columns(3)
    with c4: metric("Transactions", f"{transaction_count:,.0f}", icon="#")
    with c5: metric("Items Sold", f"{items_sold:,.0f}", icon="I")
    with c6: metric("Average Order Value", f"{aov:,.2f}", icon="A")

    section_header("Performance Trends", "Revenue and profit movement across the selected period")
    left, right = st.columns([1.55, 1])
    with left:
        trend = trans.groupby("sale_day", as_index=False).agg(
            Revenue=("total_amount", "sum"),
            Profit=("profit", "sum"),
        )
        trend["Revenue MA7"] = trend["Revenue"].rolling(7, min_periods=1).mean()
        trend["Profit MA7"] = trend["Profit"].rolling(7, min_periods=1).mean()
        fig = px.line(
            trend,
            x="sale_day",
            y=["Revenue MA7", "Profit MA7"],
            markers=True,
            color_discrete_sequence=BLUE_COLORS,
        )
        for index, trace in enumerate(fig.data):
            trace.update(
                line=dict(color=BLUE_COLORS[index], width=3),
                marker=dict(color=BLUE_COLORS[index], size=7),
            )
        fig.update_layout(
            legend=dict(orientation="h", y=1.02, x=0),
            yaxis_title="Amount",
        )
        show_chart(layout(fig, height=360, title="Revenue & Profit Trend"), width="stretch")

    with right:
        category = df.groupby("category_name", as_index=False)["total"].sum()
        category = category.sort_values("total", ascending=False).head(8)
        fig = px.bar(category, x="total", y="category_name", orientation="h",
                     text="total", color="total", color_continuous_scale=BLUE_SCALE,
                     title="Category Contribution")
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_title="", yaxis_title="")
        show_chart(layout(fig, height=360), width="stretch")

    section_header("Performance Ranking", "The strongest products and branches in the selected view")
    c1, c2 = st.columns(2)
    with c1:
        product = df.groupby("item_name", as_index=False)["total"].sum().nlargest(6, "total")
        show_chart(bar_chart(product, "item_name", "total", title="Top Performing Products"), width="stretch")
    with c2:
        branch = df.groupby("branch_name", as_index=False)["profit"].sum().sort_values("profit", ascending=False)
        show_chart(bar_chart(branch, "branch_name", "profit", title="Branch Profit Ranking"), width="stretch")

    section_header("Intelligence Summary", "Evidence-based findings with practical next actions")
    for insight in generate_insights(trans, df):
        tone = "green" if insight["type"] in ("Profitability", "Financial") else ("blue" if insight["type"] in ("Performance", "Statistical") else "orange")
        st.markdown(
            f'<div class="insight-card {tone}">'
            f'<div class="insight-category">{insight["type"]}</div>'
            f'<h3>{insight["finding"]}</h3>'
            f'<p><strong>Evidence:</strong> {insight["evidence"]}</p>'
            f'<p><strong>Interpretation:</strong> {insight["interpretation"]}</p>'
            f'<p><strong>Recommendation:</strong> {insight["recommendation"]}</p>'
            '</div>',
            unsafe_allow_html=True,
        )


def profiling(df):
    st.markdown("### Statistical Profiling")
    variables = {
        "Revenue": df["total"],
        "Profit": df["profit"],
        "Quantity": df["quantity"],
        "Cost": df["cost"],
        "Weight": df["weight_grams"],
        "Transaction Value": df["total_amount"],
    }
    selected = st.selectbox("Variable", list(variables))
    series = variables[selected]
    stats = descriptive_stats(series)
    c1, c2 = st.columns([1, 1])
    with c1:
        st.dataframe(pd.DataFrame({"Metric": list(stats.keys()), "Value": list(stats.values())}).set_index("Metric"),
                     width="stretch")
    with c2:
        show_chart(histogram(series, f"{selected} Distribution", selected), width="stretch")

    st.markdown("#### Distribution Interpretation")
    skew = stats.get("Skewness", 0)
    kurt = stats.get("Kurtosis", 0)
    shape = "approximately symmetric" if abs(skew) < 0.5 else ("right-skewed" if skew > 0 else "left-skewed")
    st.info(f"{selected} is {shape} (skewness {skew:.2f}). Kurtosis is {kurt:.2f}; "
            "higher absolute values indicate heavier tails and greater tail risk.")

    st.markdown("#### Box Plot & Outlier Context")
    show_chart(box_chart(df, y=series.name if hasattr(series, "name") else "value",
                              title=f"{selected} Box Plot"), width="stretch")


def revenue_intelligence(df, trans):
    st.markdown("### Revenue & Sales Intelligence")
    daily = trans.groupby("sale_day", as_index=False)["total_amount"].sum()
    weekly = trans.set_index("sale_date").resample("W")["total_amount"].sum().reset_index()
    monthly = trans.set_index("sale_date").resample("ME")["total_amount"].sum().reset_index()
    tab1, tab2, tab3 = st.tabs(["Daily", "Weekly", "Monthly"])
    with tab1: show_chart(line_chart(daily, "sale_day", "total_amount", title="Daily Revenue"), width="stretch")
    with tab2: show_chart(line_chart(weekly, "sale_date", "total_amount", title="Weekly Revenue"), width="stretch")
    with tab3: show_chart(line_chart(monthly, "sale_date", "total_amount", title="Monthly Revenue"), width="stretch")

    if len(monthly) > 1:
        monthly["MoM Growth"] = monthly["total_amount"].pct_change()
        st.dataframe(monthly.set_index("sale_date").tail(12), width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        branch = trans.groupby("branch_name", as_index=False)["total_amount"].sum().sort_values("total_amount", ascending=False)
        show_chart(bar_chart(branch, "branch_name", "total_amount", title="Revenue by Branch"), width="stretch")
    with c2:
        weekday = df.groupby("weekday", as_index=False)["total"].sum()
        show_chart(bar_chart(weekday, "weekday", "total", title="Revenue by Weekday"), width="stretch")


def profitability(df, trans):
    st.markdown("### Profitability Analysis")
    product = df.groupby("item_name", as_index=False).agg(Revenue=("total", "sum"), Profit=("profit", "sum"))
    product["Margin"] = product["Profit"] / product["Revenue"]
    product = product.replace([np.inf, -np.inf], np.nan).dropna()

    c1, c2 = st.columns(2)
    with c1:
        show_chart(scatter(product, "Revenue", "Profit", color="Margin", size="Revenue",
                                title="Product Revenue vs Profit Efficiency"), width="stretch")
    with c2:
        category = df.groupby("category_name", as_index=False).agg(Revenue=("total", "sum"), Profit=("profit", "sum"))
        category["Margin"] = category["Profit"] / category["Revenue"]
        fig = px.bar(category.sort_values("Margin"), x="category_name", y="Margin",
                     color="Margin", color_continuous_scale=BLUE_SCALE,
                     title="Category Profit Margin")
        show_chart(layout(fig), width="stretch")

    median_revenue = product["Revenue"].median()
    median_margin = product["Margin"].median()
    product["Segment"] = np.select(
        [(product["Revenue"] >= median_revenue) & (product["Margin"] >= median_margin),
         (product["Revenue"] >= median_revenue) & (product["Margin"] < median_margin),
         (product["Revenue"] < median_revenue) & (product["Margin"] >= median_margin)],
        ["High Revenue / High Margin", "High Revenue / Low Margin", "Low Revenue / High Margin"],
        default="Low Revenue / Low Margin",
    )
    st.markdown("#### Product Profitability Segmentation")
    st.dataframe(product.sort_values("Profit", ascending=False), width="stretch")

    st.markdown("#### Branch Margin Comparison")
    branch = df.groupby("branch_name", as_index=False).agg(Revenue=("total", "sum"), Profit=("profit", "sum"))
    branch["Margin"] = branch["Profit"] / branch["Revenue"]
    show_chart(bar_chart(branch, "branch_name", "Margin", title="Branch Profit Margin"), width="stretch")


def product_intelligence(df):
    st.markdown("### Product Performance Intelligence")
    product = df.groupby("item_name", as_index=False).agg(
        Revenue=("total", "sum"), Profit=("profit", "sum"),
        Quantity=("quantity", "sum"), Transactions=("sale_id", "nunique"))
    product["Margin"] = product["Profit"] / product["Revenue"]
    product["Revenue Share"] = product["Revenue"] / product["Revenue"].sum()
    product["Revenue Rank"] = product["Revenue"].rank(ascending=False, method="min").astype(int)
    product["Cumulative Share"] = product.sort_values("Revenue Rank")["Revenue Share"].cumsum()

    c1, c2 = st.columns(2)
    with c1:
        top = product.nlargest(12, "Revenue")
        show_chart(bar_chart(top, "item_name", "Revenue", title="Top Products"), width="stretch")
    with c2:
        show_chart(scatter(product, "Quantity", "Revenue", size="Profit",
                                title="Quantity vs Revenue (bubble = profit)"), width="stretch")

    st.dataframe(product.sort_values("Revenue", ascending=False), width="stretch")


def branch_intelligence(df, trans):
    st.markdown("### Branch Performance Analysis")
    item = df.groupby("branch_name", as_index=False).agg(
        Revenue=("total", "sum"), Profit=("profit", "sum"),
        Items=("quantity", "sum"), Transactions=("sale_id", "nunique"))
    item["Margin"] = item["Profit"] / item["Revenue"]
    item["Average Ticket"] = item["Revenue"] / item["Transactions"]

    c1, c2 = st.columns(2)
    with c1:
        show_chart(bar_chart(item, "branch_name", "Revenue", title="Branch Revenue"), width="stretch")
    with c2:
        show_chart(bar_chart(item, "branch_name", "Profit", title="Branch Profit"), width="stretch")

    daily = trans.groupby(["sale_day", "branch_name"], as_index=False)["total_amount"].sum()
    fig = px.line(daily, x="sale_day", y="total_amount", color="branch_name",
                  markers=True, color_discrete_sequence=BLUE_COLORS,
                  title="Branch Revenue Trend")
    fig.update_traces(line=dict(width=3), marker=dict(size=6))
    show_chart(layout(fig), width="stretch")
    st.dataframe(item.sort_values("Profit", ascending=False), width="stretch")


def relationships(df):
    st.markdown("### Correlation & Relationship Analysis")
    numeric = df[["quantity", "cost", "profit", "total", "weight_grams", "total_amount"]].copy()
    numeric = numeric.fillna(numeric.median())
    corr_p = numeric.corr(method="pearson")
    corr_s = numeric.corr(method="spearman")
    tab1, tab2 = st.tabs(["Pearson", "Spearman"])
    for tab, corr, method in [(tab1, corr_p, "Pearson"), (tab2, corr_s, "Spearman")]:
        with tab:
            fig = px.imshow(corr, text_auto=".2f",
                            color_continuous_scale=[
                                [0, "#102A43"], [0.5, "#EFF6FF"], [1, "#2878E5"]
                            ], zmin=-1, zmax=1,
                            title=f"{method} Correlation Matrix")
            show_chart(layout(fig), width="stretch")

    x = st.selectbox("X variable", numeric.columns, index=3)
    y = st.selectbox("Y variable", numeric.columns, index=2)
    show_chart(scatter(numeric, x, y, title=f"{x} vs {y}"), width="stretch")
    st.caption("Correlation indicates association, not causation.")


def anomalies(df):
    st.markdown("### Outlier & Anomaly Detection")
    variable = st.selectbox("Transaction variable", ["total", "profit", "quantity", "cost", "weight_grams"])
    iqr_mask = iqr_flags(df[variable])
    z_mask = zscore_flags(df[variable])
    flags = df.loc[iqr_mask | z_mask].copy()
    flags["IQR Outlier"] = iqr_mask.loc[flags.index]
    flags["Z-Score Outlier"] = z_mask.loc[flags.index]

    c1, c2, c3 = st.columns(3)
    with c1: metric("IQR Outliers", f"{iqr_mask.sum():,.0f}")
    with c2: metric("Z-Score Outliers", f"{z_mask.sum():,.0f}")
    with c3: metric("Combined", f"{len(flags):,.0f}")

    show_chart(box_chart(df, y=variable, x="branch_name", title=f"{variable} by Branch"), width="stretch")
    st.dataframe(flags[["sale_id", "sale_date", "branch_name", "item_name", variable,
                        "IQR Outlier", "Z-Score Outlier"]].sort_values(variable, ascending=False),
                 width="stretch")
    st.info("Potential implications: unusually high values may indicate bulk sales or data errors; "
            "negative/low values may reveal discounts, returns, or weak margin controls. "
            "Validate anomalies before operational action.")


def pareto_abc(df):
    st.markdown("### Pareto & ABC Analysis")
    dimension = st.selectbox("Dimension", ["item_name", "category_name", "branch_name"])
    table = pareto_table(df, dimension, "total")
    fig = px.bar(table, x=dimension, y="Revenue", color="ABC",
                 color_discrete_map={"A": "#102A43", "B": "#2878E5", "C": "#9CC8F5"},
                 title=f"Pareto Analysis by {dimension}")
    fig.add_scatter(x=table[dimension], y=table["Cumulative"], name="Cumulative %",
                    yaxis="y2", line=dict(color="#4B9BFA", width=3))
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 1],
                                  tickformat=".0%"), yaxis_title="Revenue",
                      legend=dict(orientation="h"))
    show_chart(layout(fig), width="stretch")
    st.dataframe(table, width="stretch")


def data_explorer(df):
    st.markdown("### Detailed Data Explorer")
    search = st.text_input("Search item or branch")
    view = df.copy()
    if search:
        mask = view["item_name"].str.contains(search, case=False, na=False) | \
               view["branch_name"].str.contains(search, case=False, na=False)
        view = view[mask]

    st.caption(f"{len(view):,.0f} matching item-level records")
    st.dataframe(view, width="stretch")
    st.download_button(
        "Download filtered data",
        view.to_csv(index=False).encode("utf-8-sig"),
        file_name="filtered_sales.csv",
        mime="text/csv",
    )
