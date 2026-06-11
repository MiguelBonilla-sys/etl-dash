import pandas as pd

CHAINED_FILTERS = [
    "MES",
    "MEDICO TRATANTE",
    "CATEGORIA",
    "CLASE",
    "TIPO DE PROCEDIMIENTO",
    "METODO DE PAGO",
]

INDEPENDENT_FILTERS = ["SEXO", "NUEVO O ANTIGUO"]

ALL_OPTION = "Todos"


def get_chained_options(df: pd.DataFrame, selected: dict) -> dict[str, list[str]]:
    """
    Returns available options for each chained filter.
    Each filter's options are computed from the df already constrained by all
    upstream (earlier in CHAINED_FILTERS) selections.
    """
    options: dict[str, list[str]] = {}
    current = df.copy()

    for col in CHAINED_FILTERS:
        if col not in df.columns:
            continue
        vals = sorted(current[col].dropna().astype(str).unique().tolist())
        options[col] = vals
        sel = selected.get(col, ALL_OPTION)
        if sel != ALL_OPTION and sel in vals:
            current = current[current[col].astype(str) == sel]

    return options


def get_independent_options(df: pd.DataFrame) -> dict[str, list[str]]:
    return {
        col: sorted(df[col].dropna().astype(str).unique().tolist())
        for col in INDEPENDENT_FILTERS
        if col in df.columns
    }


def apply_filters(df: pd.DataFrame, selected: dict) -> pd.DataFrame:
    result = df.copy()
    for col in CHAINED_FILTERS + INDEPENDENT_FILTERS:
        sel = selected.get(col, ALL_OPTION)
        if sel != ALL_OPTION and col in result.columns:
            result = result[result[col].astype(str) == sel]
    return result
