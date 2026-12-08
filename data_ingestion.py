from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st


@st.cache_data(ttl="1h", max_entries=3, scope="session")
def load_sales(source: str | bytes) -> pd.DataFrame:
    workbook = BytesIO(source) if isinstance(source, bytes) else source
    df = pd.read_excel(workbook)
    required_columns = {
        "sale_id", "sale_date", "sale_branch_id", "branch_name",
        "item_name", "quantity", "cost", "profit", "total",
        "category_name", "total_amount", "status",
    }
    missing_columns = sorted(required_columns.difference(df.columns))
    if missing_columns:
        raise ValueError(
            "Workbook is missing required columns: "
            + ", ".join(missing_columns)
        )

    df["sale_date"] = pd.to_datetime(df["sale_date"], errors="coerce")
    numeric_columns = [
        "quantity", "cost", "profit", "total", "category_id",
        "weight_grams", "total_amount",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")
    text_columns = [
        "branch_name", "item_name", "item_type", "category_name", "status",
    ]
    for column in text_columns:
        df[column] = df[column].fillna("Unknown").astype(str)
    df["sale_id"] = pd.to_numeric(df["sale_id"], errors="coerce")
    df["sale_month"] = df["sale_date"].dt.to_period("M").astype(str)
    df["sale_week"] = df["sale_date"].dt.to_period("W").astype(str)
    df["sale_day"] = df["sale_date"].dt.strftime("%Y-%m-%d")
    df["weekday"] = df["sale_date"].dt.day_name()
    return df
