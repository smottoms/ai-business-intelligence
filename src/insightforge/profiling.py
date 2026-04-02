import numpy as np
import pandas as pd


def summarize_dataframe(df: pd.DataFrame) -> dict:
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()
    datetime_cols = df.select_dtypes(include=["datetime64[ns]", "datetime64[ns, UTC]"]).columns.tolist()

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "numeric_columns": numeric_cols,
        "categorical_columns": categorical_cols,
        "datetime_columns": datetime_cols,
        "missing_values": df.isna().sum().sort_values(ascending=False),
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_stats": df[numeric_cols].describe().T if numeric_cols else pd.DataFrame(),
    }


def detect_primary_date_column(df: pd.DataFrame):
    datetime_cols = df.select_dtypes(include=["datetime64[ns]", "datetime64[ns, UTC]"]).columns.tolist()
    return datetime_cols[0] if datetime_cols else None


def detect_primary_value_column(df: pd.DataFrame):
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    priority_names = ["sales", "revenue", "profit", "amount", "price", "cost"]
    for name in priority_names:
        for col in numeric_cols:
            if name in col.lower():
                return col
    return numeric_cols[0] if numeric_cols else None
