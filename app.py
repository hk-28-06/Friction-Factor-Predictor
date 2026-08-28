"""
Friction Factor Predictor — ML-based prediction of Darcy friction
factor in internal pipe flow, trained on Nikuradse's 1933 sand-
roughness experiments.
"""

import io
import os

import joblib
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from physics import colebrook_white, flow_regime, haaland, moody_curve, swamee_jain
from theme import HERO_SVG, THEME_CSS, regime_color

st.set_page_config(
    page_title="Friction Factor Predictor",
    page_icon="\U0001F30A",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.markdown(THEME_CSS, unsafe_allow_html=True)

MODEL_PATH = "model/friction_model.joblib"
ROUGHNESS_LABELS = {
    15.0: "1/15 — very rough (coarse sand)",
    30.6: "1/30.6 — rough",
    60.0: "1/60 — moderately rough",
    126.0: "1/126 — moderately smooth",
    252.0: "1/252 — smooth",
    507.0: "1/507 — very smooth (fine sand)",
}


@st.cache_resource
def load_bundle():
    if not os.path.exists(MODEL_PATH):
        return None
    return joblib.load(MODEL_PATH)


def predict_ml(bundle, re: float, inv_roughness: float) -> float:
    X = pd.DataFrame(
        {"Log_Reynolds": [np.log10(re)], "Inverse_Roughness": [inv_roughness]}
    )
    return float(bundle["model"].predict(X)[0])


def build_pdf_report(re, eD, inv_e, regime, f_ml, f_cw, f_sj, f_ha, model_name) -> bytes:
    from fpdf import FPDF

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Friction Factor Prediction Report", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 6, "ML-based prediction of Darcy friction factor in pipe flow", ln=True)
    pdf.ln(6)

    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Inputs", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, f"Reynolds number (Re):        {re:,.0f}", ln=True)
    pdf.cell(0, 7, f"Relative roughness (eps/D):  {eD:.6f}", ln=True)
    pdf.cell(0, 7, f"Inverse roughness (1/e):     {inv_e:.2f}", ln=True)
    pdf.cell(0, 7, f"Flow regime:                 {regime}", ln=True)
    pdf.ln(4)

    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, "Predicted Darcy friction factor", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, f"ML model ({model_name}):      f = {f_ml:.6f}", ln=True)
    pdf.cell(0, 7, f"Colebrook-White:               f = {f_cw:.6f}", ln=True)
    pdf.cell(0, 7, f"Swamee-Jain:                    f = {f_sj:.6f}", ln=True)
    pdf.cell(0, 7, f"Haaland:                        f = {f_ha:.6f}", ln=True)
    pdf.ln(4)

    diff_pct = abs(f_ml - f_cw) / f_cw * 100 if f_cw else 0
    pdf.set_font("Helvetica", "I", 10)
    pdf.multi_cell(
        0,
        6,
        f"The ML prediction deviates {diff_pct:.2f}% from the Colebrook-White reference "
        f"equation at this operating point.",
    )

    return bytes(pdf.output())


def main():
    bundle = load_bundle()

    st.markdown(HERO_SVG, unsafe_allow_html=True)
    st.markdown(
        '<div class="eyebrow">ML · PIPE FLOW · NIKURADSE 1933</div>'
        '<h1 style="margin-top:0;">Friction Factor Predictor</h1>'
        '<div class="subtle">Machine-learning prediction of the Darcy friction factor, '
        "benchmarked live against the classical Colebrook-White, Swamee-Jain, and Haaland "
        "correlations.</div>",
        unsafe_allow_html=True,
    )
    st.write("")

    if bundle is None:
        st.error(
            "No trained model found at `model/friction_model.joblib`. "
            "Run `python train_model.py` once before launching the app."
        )
        st.stop()

    # ---------------- Input panel ----------------
    with st.container(border=True):
        st.markdown('<div class="eyebrow">FLOW CONDITIONS</div>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns([2, 2, 1])
        with c1:
            re = st.slider(
                "Reynolds number (Re)",
                min_value=600,
                max_value=1_000_000,
                value=100_000,
                step=100,
                help="Ratio of inertial to viscous forces. Re < 2300: laminar. Re > 4000: turbulent.",
            )
            re = st.number_input("Or type Re exactly", min_value=1, value=int(re), step=100)
        with c2:
            inv_e = st.select_slider(
                "Relative roughness (1/e)",
                options=[15.0, 30.6, 60.0, 126.0, 252.0, 507.0],
                value=126.0,
                format_func=lambda v: ROUGHNESS_LABELS[v],
            )
            eD = 1.0 / inv_e
        with c3:
            regime = flow_regime(re)
            st.markdown(
                f'<div style="margin-top:28px; padding:10px 14px; border-radius:8px; '
                f'border:1px solid {regime_color(regime)}; text-align:center;">'
                f'<div style="font-size:0.7rem; color:var(--text-mid); letter-spacing:0.08em;">REGIME</div>'
                f'<div style="font-family:\'Space Grotesk\',sans-serif; font-weight:700; '
                f'color:{regime_color(regime)}; font-size:1.1rem;">{regime}</div></div>',
                unsafe_allow_html=True,
            )

    # ---------------- Predictions ----------------
    f_ml = predict_ml(bundle, re, inv_e)
    f_cw = colebrook_white(re, eD)
    f_sj = swamee_jain(re, eD)
    f_ha = haaland(re, eD)

    st.write("")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric(f"ML prediction ({bundle['model_name']})", f"{f_ml:.5f}")
    m2.metric("Colebrook-White", f"{f_cw:.5f}")
    m3.metric("Swamee-Jain", f"{f_sj:.5f}")
    m4.metric("Haaland", f"{f_ha:.5f}")

    diff_pct = abs(f_ml - f_cw) / f_cw * 100 if f_cw else 0.0
    st.caption(f"ML prediction deviates **{diff_pct:.2f}%** from the Colebrook-White reference at this point.")

    st.write("")
    tab1, tab2, tab3 = st.tabs(["Moody chart", "Model comparison", "About the data"])

    # ---------------- Moody chart ----------------
    with tab1:
        fig = go.Figure()
        palette = ["#5EC8FF", "#39FF88", "#FFB454", "#C77DFF", "#FF6B6B", "#8FA1B0"]
        for i, level in enumerate(sorted(ROUGHNESS_LABELS)):
            re_curve, f_curve = moody_curve(1.0 / level)
            fig.add_trace(
                go.Scatter(
                    x=re_curve,
                    y=f_curve,
                    mode="lines",
                    name=f"1/e = {level:g}",
                    line=dict(width=1.6, color=palette[i % len(palette)]),
                    opacity=0.7,
                )
            )
        fig.add_trace(
            go.Scatter(
                x=[re],
                y=[f_ml],
                mode="markers",
                name="Your prediction (ML)",
                marker=dict(size=14, color="#39FF88", symbol="star", line=dict(width=1, color="#0B0F14")),
            )
        )
        fig.update_layout(
            xaxis=dict(type="log", title="Reynolds number (Re)", gridcolor="#26323D", color="#8FA1B0"),
            yaxis=dict(type="log", title="Darcy friction factor (f)", gridcolor="#26323D", color="#8FA1B0"),
            plot_bgcolor="#131A22",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#E8EDF2", family="Inter"),
            legend=dict(bgcolor="rgba(0,0,0,0)"),
            height=520,
            margin=dict(l=10, r=10, t=20, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)
        st.caption(
            "Each curve is the Colebrook-White solution for one of Nikuradse's six roughness levels. "
            "The star marks your ML prediction at the chosen (Re, 1/e)."
        )

    # ---------------- Model comparison ----------------
    with tab2:
        st.markdown('<div class="eyebrow">TRAINING METRICS (held-out test set)</div>', unsafe_allow_html=True)
        metrics_df = pd.DataFrame(bundle["metrics"])[["Model", "MAE", "RMSE", "R2", "CV_R2_mean", "CV_R2_std"]]
        metrics_df.columns = ["Model", "MAE", "RMSE", "R²", "CV R² (mean)", "CV R² (std)"]
        st.dataframe(metrics_df.style.format({c: "{:.6f}" for c in metrics_df.columns[1:]}), use_container_width=True)
        st.caption(
            f"Trained on {bundle['n_samples']} points from Nikuradse (1933). "
            f"Production model: **{bundle['model_name']}**, refit on the full dataset."
        )

        bar = go.Figure(
            go.Bar(
                x=["ML model", "Colebrook-White", "Swamee-Jain", "Haaland"],
                y=[f_ml, f_cw, f_sj, f_ha],
                marker_color=["#39FF88", "#5EC8FF", "#FFB454", "#C77DFF"],
            )
        )
        bar.update_layout(
            plot_bgcolor="#131A22",
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#E8EDF2"),
            yaxis=dict(title="Friction factor (f)", gridcolor="#26323D"),
            height=360,
            margin=dict(l=10, r=10, t=20, b=10),
        )
        st.plotly_chart(bar, use_container_width=True)

    # ---------------- About the data ----------------
    with tab3:
        st.markdown(
            """
Nikuradse's 1933 experiments measured pressure drop in pipes with sand
grains glued to the inner wall at six controlled roughness ratios,
producing the data the Colebrook-White equation — and the Moody chart —
were built from and validated against.

**Dataset:** 6 runs, 362 valid points after cleaning · Reynolds number
range ≈ 4.3×10³ – 1.0×10⁶ · relative roughness 1/e ∈ {15, 30.6, 60, 126, 252, 507}

**Model:** Extra Trees regressor on `log₁₀(Re)` and `1/e` → Darcy friction
factor `f`, selected for best cross-validated R² (0.998) among Random
Forest and Extra Trees candidates.
            """
        )

    # ---------------- PDF report ----------------
    st.write("")
    with st.container(border=True):
        st.markdown('<div class="eyebrow">EXPORT</div>', unsafe_allow_html=True)
        pdf_bytes = build_pdf_report(re, eD, inv_e, regime, f_ml, f_cw, f_sj, f_ha, bundle["model_name"])
        st.download_button(
            "Download PDF report",
            data=pdf_bytes,
            file_name=f"friction_factor_report_Re{int(re)}.pdf",
            mime="application/pdf",
        )


if __name__ == "__main__":
    main()
