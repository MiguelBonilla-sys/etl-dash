import streamlit as st
import pandas as pd


def _card(col, label: str, value: str, color: str) -> None:
    col.markdown(
        f"""
        <div style="
            background:{color}14;
            border-radius:10px;
            padding:20px 24px;
            border-left:4px solid {color};
        ">
            <p style="margin:0;font-size:11px;color:#888;font-weight:600;
                      text-transform:uppercase;letter-spacing:.7px">{label}</p>
            <p style="margin:8px 0 0;font-size:2rem;font-weight:700;
                      color:#1a1a2e;line-height:1.1">{value}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render(df: pd.DataFrame) -> None:
    total = df["VALOR"].sum()
    atenciones = len(df)
    pacientes = df[["NOMBRE", "APELLIDO"]].drop_duplicates().shape[0]

    c1, c2, c3 = st.columns(3)
    _card(c1, "Total Facturado", f"${total:,.0f}", "#1f77b4")
    _card(c2, "N° Atenciones", f"{atenciones:,}", "#2ca02c")
    _card(c3, "Pacientes Únicos", f"{pacientes:,}", "#ff7f0e")
    st.markdown("<div style='margin-top:8px'></div>", unsafe_allow_html=True)
