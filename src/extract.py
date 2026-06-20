import pandas as pd
import os
import requests


# ============================
#  LOAD EXCEL FILE
# ============================
def load_excel(path: str):
    """
    Load dataset Excel (.xlsx, .xls)
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    return pd.read_excel(path)


# ============================
#  LOAD JSON FROM FILE
# ============================
def load_json_file(path: str):
    """
    Load JSON from local file.
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    return pd.read_json(path)