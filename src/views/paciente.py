import streamlit as st
import pandas as pd

_DISPLAY_COLS = [
    "FECHA", "NOMBRE", "APELLIDO", "PROCEDIMIENTO",
    "MEDICO TRATANTE", "VALOR", "METODO DE PAGO", "OBSERVACION",
]


def render(df: pd.DataFrame) -> None:
    st.subheader("Historial por Paciente")
    query = st.text_input("Buscar por nombre o apellido", placeholder="Ej: García")

    if not query.strip():
        st.info("Ingresá un nombre o apellido para buscar.")
        return

    q = query.strip().upper()
    mask = (
        df["NOMBRE"].astype(str).str.upper().str.contains(q, na=False)
        | df["APELLIDO"].astype(str).str.upper().str.contains(q, na=False)
    )
    result = df[mask].sort_values("FECHA", ascending=True, na_position="last")

    if result.empty:
        st.warning(f"No se encontraron registros para '{query}'.")
        return

    cols = [c for c in _DISPLAY_COLS if c in result.columns]
    st.caption(f"{len(result)} registro(s) encontrado(s)")
    st.dataframe(result[cols].reset_index(drop=True), use_container_width=True)
