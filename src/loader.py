import pandas as pd

REQUIRED_COLUMNS = [
    "FECHA", "MES", "NOMBRE", "APELLIDO", "SEXO",
    "MEDICO TRATANTE", "TIPO DE PROCEDIMIENTO", "PROCEDIMIENTO",
    "CATEGORIA", "CLASE", "VALOR", "METODO DE PAGO",
]

_CICLO_VIDA_MAP = {
    "SIN INF": "SIN INFORMACIÓN",
    "SIN IF": "SIN INFORMACIÓN",
    "IN INF": "SIN INFORMACIÓN",
}


def load_excel(uploaded_file) -> tuple[pd.DataFrame | None, str | None]:
    try:
        df = pd.read_excel(uploaded_file, engine="openpyxl")
    except Exception as e:
        return None, f"No se pudo leer el archivo: {e}"

    df.columns = (
        df.columns.str.strip()
        .str.replace("\n", " ", regex=False)
        .str.replace("  ", " ", regex=False)
        .str.upper()
    )

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        return None, f"Columnas faltantes: {', '.join(missing)}"

    df["SEXO"] = df["SEXO"].astype(str).str.strip().str.title()
    df["FECHA"] = pd.to_datetime(df["FECHA"], errors="coerce")
    df["VALOR"] = pd.to_numeric(df["VALOR"], errors="coerce").fillna(0)

    if "CICLO DE VIDA" in df.columns:
        normalized = df["CICLO DE VIDA"].astype(str).str.strip().str.upper()
        df["CICLO DE VIDA"] = normalized.replace(_CICLO_VIDA_MAP)

    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()

    return df, None
