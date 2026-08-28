"""
Loads and cleans Nikuradse's 1933 sand-roughness pipe friction dataset.

The ORIGINAL raw file (data/nikuradse_data.xls) stores six experimental
runs (A-F) side by side, each as a block of four columns:
[index, f, 1/e (inverse relative roughness), Re]. `load_nikuradse_raw()`
reshapes that wide, multi-block layout into one tidy table.

For everyday use (the app, retraining), `load_nikuradse()` instead reads
the already-cleaned `data/nikuradse_clean.csv` shipped in this repo, so
the app and training script never need an .xls engine (xlrd) at deploy
time. Regenerate that CSV with `python prepare_data.py` if the raw
source ever changes.
"""

import numpy as np
import pandas as pd

RUN_COLUMNS = [
    (0, 1, 2, 3),      # Run A
    (4, 5, 6, 7),      # Run B
    (8, 9, 10, 11),    # Run C
    (12, 13, 14, 15),  # Run D
    (16, 17, 18, 19),  # Run E
    (20, 21, 22, 23),  # Run F
]

CLEAN_CSV_PATH = "data/nikuradse_clean.csv"


def load_nikuradse(path: str = CLEAN_CSV_PATH) -> pd.DataFrame:
    """Fast path used by the app and train_model.py: read the
    pre-cleaned tidy CSV (no Excel engine required)."""
    return pd.read_csv(path)


def load_nikuradse_raw(path: str = "data/nikuradse_data.xlsx") -> pd.DataFrame:
    """Rebuilds the tidy dataset from the original raw Excel export.
    Used only by prepare_data.py to regenerate the clean CSV."""
    raw = pd.read_excel(path, sheet_name=0, header=None, skiprows=2)

    blocks = []
    for _, f_col, inv_e_col, re_col in RUN_COLUMNS:
        block = raw.iloc[:, [re_col, inv_e_col, f_col]].copy()
        block.columns = ["Reynolds_Number", "Inverse_Roughness", "Friction_Factor"]
        blocks.append(block)

    df = pd.concat(blocks, ignore_index=True)
    df = df.apply(pd.to_numeric, errors="coerce")
    df = df.dropna()

    # Nikuradse's roughness levels are six fixed pipe/sand-grain ratios;
    # snap floating-point noise back onto the six canonical values.
    canonical = np.array([15.0, 30.6, 60.0, 126.0, 252.0, 507.0])
    df["Inverse_Roughness"] = df["Inverse_Roughness"].apply(
        lambda v: canonical[np.argmin(np.abs(canonical - v))]
    )
    df["Relative_Roughness"] = 1.0 / df["Inverse_Roughness"]

    # Drop physically invalid rows (Re or f must be positive)
    df = df[(df["Reynolds_Number"] > 0) & (df["Friction_Factor"] > 0)]
    df = df.reset_index(drop=True)

    return df[["Reynolds_Number", "Inverse_Roughness", "Relative_Roughness", "Friction_Factor"]]
