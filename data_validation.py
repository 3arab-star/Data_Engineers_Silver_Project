import pandas as pd


def validate_sales(df: pd.DataFrame) -> dict:
    required = {
        "sale_id", "sale_date", "sale_branch_id", "branch_name",
        "item_name", "quantity", "cost", "profit", "total",
        "category_name", "total_amount", "status",
    }
    missing_columns = sorted(required.difference(df.columns))
    duplicate_ids = int(df["sale_id"].duplicated().sum())
    missing_dates = int(df["sale_date"].isna().sum())
    negative_profit_rows = int((df["profit"] < 0).sum())
    return {
        "rows": len(df),
        "transactions": int(df["sale_id"].nunique()),
        "missing_columns": missing_columns,
        "duplicate_ids": duplicate_ids,
        "missing_dates": missing_dates,
        "negative_profit_rows": negative_profit_rows,
        "status_counts": df["status"].value_counts(dropna=False).to_dict(),
    }
