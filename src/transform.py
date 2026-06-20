import pandas as pd
import numpy as np

def clean_columns(df: pd.DataFrame):
    df.columns = (
        df.columns.str.lower()
        .str.replace(" ", "_")
        .str.replace(r"[^\w]", "", regex=True)
    )
    return df


def handle_missing(df: pd.DataFrame):
    return df.fillna(df.median(numeric_only=True))


def detect_outliers(df: pd.DataFrame, col: str):
    Q1 = df[col].quantile(0.25)
    Q3 = df[col].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    df["is_outlier"] = (df[col] < lower) | (df[col] > upper)
    return df

def merge_dataset(df1, df2, key_cols):
    return df1.merge(df2, on=key_cols, how="left")