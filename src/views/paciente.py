import streamlit as st
import pandas as pd

_DISPLAY_COLS = [
    "FECHA", "NOMBRE", "APELLIDO", "PROCEDIMIENTO",
    "MEDICO TRATANTE", "VALOR", "METODO DE PAGO", "OBSERVACION",
]


def render(df: pd.DataFrame) -> None:
    st.subheader("Historial por Paciente")

    pacientes = (
        df[["NOMBRE", "APELLIDO"]]
        .dropna()
        .drop_duplicates()
        .assign(FULL=lambda d: d["APELLIDO"].str.strip() + ", " + d["NOMBRE"].str.strip())
        .sort_values("FULL")["FULL"]
        .tolist()
    )

    if not pacientes:
        st.info("No hay pacientes en la selección actual.")
        return

    selected = st.selectbox("Seleccioná un paciente", options=["— Seleccioná —"] + pacientes)

    if selected == "— Seleccioná —":
        st.info("Seleccioná un paciente para ver su historial.")
        return

    apellido, nombre = [p.strip() for p in selected.split(",", 1)]
    mask = (
        df["APELLIDO"].astype(str).str.strip() == apellido
    ) & (
        df["NOMBRE"].astype(str).str.strip() == nombre
    )
    result = df[mask].sort_values("FECHA", ascending=True, na_position="last")

    cols = [c for c in _DISPLAY_COLS if c in result.columns]
    st.caption(f"{len(result)} registro(s)")
    st.dataframe(result[cols].reset_index(drop=True), use_container_width=True)
