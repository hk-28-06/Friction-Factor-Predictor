"""
Regenerates data/nikuradse_clean.csv from the original raw Excel file.

Only needed if the raw source data changes. Requires an .xls-capable
environment (e.g. `libreoffice --headless --convert-to xlsx` run once
on data/nikuradse_data.xls to produce data/nikuradse_data.xlsx, since
xlrd is not guaranteed to be installed).

Normal app usage and train_model.py do NOT need this script — they
read the already-committed data/nikuradse_clean.csv directly.
"""

from data_loader import load_nikuradse_raw, CLEAN_CSV_PATH

if __name__ == "__main__":
    df = load_nikuradse_raw()
    df.to_csv(CLEAN_CSV_PATH, index=False)
    print(f"Wrote {len(df)} rows -> {CLEAN_CSV_PATH}")
