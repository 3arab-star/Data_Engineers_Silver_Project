import pandas as pd

from metrics import pareto_table


def generate_insights(trans: pd.DataFrame, df: pd.DataFrame) -> list[dict]:
    insights = []
    if trans.empty:
        return [{"type": "Data", "finding": "No valid transactions match the filters.",
                 "evidence": "The filtered transaction table is empty.",
                 "interpretation": "The selected segment has no measurable performance.",
                 "recommendation": "Broaden the date, status, branch, or category filters."}]

    revenue = float(trans["total_amount"].sum())
    profit = float(df["profit"].sum())
    margin = profit / revenue if revenue else 0

    top_product = (
        df.groupby("item_name", dropna=False)["total"].sum()
        .sort_values(ascending=False)
    )
    if not top_product.empty:
        top_name = top_product.index[0]
        share = top_product.iloc[0] / df["total"].sum() if df["total"].sum() else 0
        insights.append({
            "type": "Performance",
            "finding": f"{top_name} is the leading revenue product.",
            "evidence": f"Revenue {top_product.iloc[0]:,.2f}; share {share:.1%}.",
            "interpretation": "Concentration in this product increases dependency risk.",
            "recommendation": "Protect availability and cross-sell adjacent high-margin products.",
        })

    branch_profit = df.groupby("branch_name")["profit"].sum().sort_values(ascending=False)
    if not branch_profit.empty:
        insights.append({
            "type": "Profitability",
            "finding": f"{branch_profit.index[0]} contributes the most profit.",
            "evidence": f"Filtered profit contribution: {branch_profit.iloc[0]:,.2f}.",
            "interpretation": "This branch is a central profit engine for the selected segment.",
            "recommendation": "Replicate its pricing, mix, and operational practices across branches.",
        })

    pareto = pareto_table(df, "item_name", "total")
    top80_share = float(pareto.loc[pareto["ABC"].eq("A"), "Contribution"].sum())
    insights.append({
        "type": "Statistical",
        "finding": "Revenue concentration is measured by the A-class product set.",
        "evidence": f"A-class products account for {top80_share:.1%} of revenue.",
        "interpretation": "The 80/20 structure indicates which products deserve the strongest inventory and margin controls.",
        "recommendation": "Monitor A-class pricing and stock closely; avoid service failures on concentrated demand.",
    })

    volatility = df.groupby("sale_day")["total_amount"].sum().std()
    insights.append({
        "type": "Operational",
        "finding": "Daily revenue volatility is available for operational planning.",
        "evidence": f"Standard deviation of daily transaction revenue: {volatility:,.2f}.",
        "interpretation": "Higher variability indicates less predictable staffing and cash-flow requirements.",
        "recommendation": "Compare volatile days with promotional or weekday patterns before adjusting capacity.",
    })

    insights.append({
        "type": "Financial",
        "finding": f"The filtered segment generated {revenue:,.2f} in revenue.",
        "evidence": f"Profit: {profit:,.2f}; profit margin: {margin:.1%}.",
        "interpretation": "Margin is the key efficiency indicator; revenue growth alone does not ensure profit growth.",
        "recommendation": "Prioritize products and branches that improve both absolute profit and margin.",
    })
    return insights
