# Friction Factor Predictor

Machine-learning prediction of the Darcy friction factor for internal pipe
flow, trained on Nikuradse's 1933 sand-roughness experiments and
benchmarked live against the classical Colebrook-White, Swamee-Jain, and
Haaland correlations.

**Features**
- Interactive predictor (Reynolds number + relative roughness → friction factor)
- Live Moody chart (log-log) with your prediction overlaid on all six Nikuradse roughness curves
- Side-by-side comparison: ML model vs. Colebrook-White vs. Swamee-Jain vs. Haaland
- Flow-regime indicator (laminar / transitional / turbulent)
- One-click PDF report download

## Project structure

```
.
├── app.py                  # Streamlit app (entry point)
├── physics.py               # Classical friction-factor correlations
├── theme.py                  # Design tokens, CSS, hero visual
├── data_loader.py            # Loads the cleaned dataset
├── prepare_data.py           # (one-off) rebuilds the clean CSV from the raw .xls
├── train_model.py            # Trains and saves the ML model bundle
├── requirements.txt
├── .streamlit/config.toml    # Dark theme config
├── data/
│   ├── nikuradse_data.xls    # Original raw dataset
│   └── nikuradse_clean.csv   # Cleaned, tidy dataset (used by the app)
└── model/
    ├── friction_model.joblib # Trained model bundle (committed — app loads this directly)
    └── metrics.json
```

## Run locally

```bash
pip install -r requirements.txt
python train_model.py     # only needed if model/friction_model.joblib is missing
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io), connect the repo.
3. Set the main file path to `app.py`.
4. Deploy. `model/friction_model.joblib` is committed to the repo, so no
   training step is required at deploy time.

## Retraining

If you update `data/nikuradse_clean.csv` (or regenerate it from the raw
`.xls` via `python prepare_data.py`, which needs an `.xls`-capable
environment), re-run:

```bash
python train_model.py
```

This overwrites `model/friction_model.joblib` with a freshly trained
Extra Trees model.

## Data source

Nikuradse, J. (1933). *Strömungsgesetze in rauhen Rohren* — the classic
sand-roughened pipe experiments underlying the Colebrook-White equation
and the Moody chart. 362 valid points across 6 runs and 6 relative
roughness levels (1/e = 15, 30.6, 60, 126, 252, 507), Re ≈ 4.3×10³–1.0×10⁶.
