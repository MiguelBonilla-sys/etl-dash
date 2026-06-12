import streamlit as st
import pandas as pd

_DISPLAY_COLS = [
    "FECHA", "NOMBRE", "APELLIDO", "PROCEDIMIENTO",
    "MEDICO TRATANTE", "VALOR", "METODO DE PAGO", "OBSERVACION",
]


def _build_patient_map(df: pd.DataFrame) -> dict[str, tuple[str, str]]:
    """Devuelve {\"APELLIDO, NOMBRE\": (apellido, nombre)} sin entradas vacías."""
    result = {}
    for _, row in (
        df[["NOMBRE", "APELLIDO"]]
        .drop_duplicates()
        .iterrows()
    ):
        apellido = str(row["APELLIDO"]).strip()
        nombre = str(row["NOMBRE"]).strip()
        if apellido.lower() == "nan" or nombre.lower() == "nan":
            continue
        if not apellido or not nombre:
            continue
        key = f"{apellido}, {nombre}"
        result[key] = (apellido, nombre)
    return dict(sorted(result.items()))


def render(df: pd.DataFrame) -> None:
    st.subheader("Historial por Paciente")

    patient_map = _build_patient_map(df)

    if not patient_map:
        st.info("No hay pacientes en la selección actual.")
        return

    PLACEHOLDER = "— Seleccioná —"
    options = [PLACEHOLDER] + list(patient_map.keys())
    selected = st.selectbox("Seleccioná un paciente", options=options, key="patient_selectbox")

    if selected == PLACEHOLDER:
        st.info("Seleccioná un paciente para ver su historial.")
        return

    apellido, nombre = patient_map[selected]
    mask = (
        df["APELLIDO"].astype(str).str.strip() == apellido
    ) & (
        df["NOMBRE"].astype(str).str.strip() == nombre
    )
    result = df[mask].sort_values("FECHA", ascending=True, na_position="last")

    cols = [c for c in _DISPLAY_COLS if c in result.columns]
    st.caption(f"{len(result)} registro(s)")
    st.dataframe(result[cols].reset_index(drop=True), use_container_width=True)
