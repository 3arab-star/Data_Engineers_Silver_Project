import numpy as np
import pandas as pd


def transaction_table(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.sort_values("sale_date")
        .drop_duplicates("sale_id", keep="first")
        .copy()
    )


def descriptive_stats(series: pd.Series) -> dict:
    values = pd.to_numeric(series, errors="coerce").dropna()
    if values.empty:
        return {}
    mean = float(values.mean())
    std = float(values.std())
    return {
        "Mean": mean,
        "Median": float(values.median()),
        "Mode": float(values.mode().iloc[0]) if not values.mode().empty else np.nan,
        "Standard Deviation": std,
        "Variance": float(values.var()),
        "Minimum": float(values.min()),
        "Maximum": float(values.max()),
        "Range": float(values.max() - values.min()),
        "P25": float(values.quantile(0.25)),
        "P50": float(values.quantile(0.50)),
        "P75": float(values.quantile(0.75)),
        "IQR": float(values.quantile(0.75) - values.quantile(0.25)),
        "Coefficient of Variation": (std / mean) if mean else np.nan,
        "Skewness": float(values.skew()),
        "Kurtosis": float(values.kurt()),
        "Count": int(values.count()),
    }


def iqr_flags(series: pd.Series) -> pd.Series:
    values = pd.to_numeric(series, errors="coerce")
    q1, q3 = values.quantile([0.25, 0.75])
    iqr = q3 - q1
    return (values < q1 - 1.5 * iqr) | (values > q3 + 1.5 * iqr)


def zscore_flags(series: pd.Series, threshold: float = 3.0) -> pd.Series:
    values = pd.to_numeric(series, errors="coerce")
    std = values.std()
    if not std or pd.isna(std):
        return pd.Series(False, index=series.index)
    return ((values - values.mean()) / std).abs() > threshold


def pareto_table(df: pd.DataFrame, group: str, value: str) -> pd.DataFrame:
    result = (
        df.groupby(group, dropna=False)[value]
        .sum()
        .sort_values(ascending=False)
        .rename("Revenue")
        .reset_index()
    )
    result["Contribution"] = result["Revenue"] / result["Revenue"].sum()
    result["Cumulative"] = result["Contribution"].cumsum()
    result["Rank"] = np.arange(1, len(result) + 1)
    result["ABC"] = np.select(
        [result["Cumulative"] <= 0.80, result["Cumulative"] <= 0.95],
        ["A", "B"],
        default="C",
    )
    return result
