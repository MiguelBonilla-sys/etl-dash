import streamlit as st
import pandas as pd


def render(df: pd.DataFrame) -> None:
    total = df["VALOR"].sum()
    atenciones = len(df)
    pacientes = df[["NOMBRE", "APELLIDO"]].drop_duplicates().shape[0]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Facturado", f"${total:,.0f}")
    col2.metric("N° Atenciones", f"{atenciones:,}")
    col3.metric("Pacientes Únicos", f"{pacientes:,}")
