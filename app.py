import streamlit as st
from datetime import datetime

from src.loader import load_excel
from src.filters import (
    CHAINED_FILTERS,
    INDEPENDENT_FILTERS,
    ALL_OPTION,
    apply_filters,
    get_chained_options,
    get_independent_options,
)
from src.views import kpis, estadistica, paciente

st.set_page_config(
    page_title="Dashboard Producción Clínica",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Session state init ---
if "df" not in st.session_state:
    st.session_state.df = None
if "file_info" not in st.session_state:
    st.session_state.file_info = None
if "filters" not in st.session_state:
    st.session_state.filters = {}

# --- Sidebar ---
with st.sidebar:
    st.title("Producción Clínica")
    uploaded = st.file_uploader("Cargar Excel", type=["xlsx", "xls"])

    if uploaded:
        df_loaded, err = load_excel(uploaded)
        if err:
            st.error(err)
        else:
            st.session_state.df = df_loaded
            st.session_state.file_info = {
                "name": uploaded.name,
                "loaded_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
            }
            st.session_state.filters = {}

    if st.session_state.file_info:
        info = st.session_state.file_info
        st.caption(f"**{info['name']}**  \n{info['loaded_at']}")

    st.divider()

    if st.session_state.df is not None:
        df = st.session_state.df
        selected: dict = st.session_state.filters

        st.markdown("**Filtros**")

        chained_opts = get_chained_options(df, selected)
        for col in CHAINED_FILTERS:
            if col not in chained_opts:
                continue
            opts = [ALL_OPTION] + chained_opts[col]
            cur = selected.get(col, ALL_OPTION)
            if cur not in opts:
                cur = ALL_OPTION
            selected[col] = st.selectbox(
                col.title(), opts, index=opts.index(cur), key=f"f_{col}"
            )

        indep_opts = get_independent_options(df)
        for col in INDEPENDENT_FILTERS:
            if col not in indep_opts:
                continue
            opts = [ALL_OPTION] + indep_opts[col]
            cur = selected.get(col, ALL_OPTION)
            if cur not in opts:
                cur = ALL_OPTION
            selected[col] = st.selectbox(
                col.title(), opts, index=opts.index(cur), key=f"f_{col}"
            )

        st.session_state.filters = selected

        if st.button("Limpiar filtros", use_container_width=True):
            st.session_state.filters = {}
            st.rerun()

# --- Main ---
if st.session_state.df is None:
    st.title("Dashboard de Producción Clínica")
    st.info("Cargá el archivo Excel de producción desde el panel lateral para comenzar.")
    st.stop()

df_filtered = apply_filters(st.session_state.df, st.session_state.filters)

kpis.render(df_filtered)
st.divider()

tab_stats, tab_paciente = st.tabs(["Estadística", "Historial por Paciente"])

with tab_stats:
    estadistica.render(df_filtered)

with tab_paciente:
    paciente.render(df_filtered)

st.divider()
col_dl, col_info = st.columns([1, 6])
with col_dl:
    csv_bytes = df_filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Descargar CSV",
        data=csv_bytes,
        file_name="resultados.csv",
        mime="text/csv",
    )
with col_info:
    st.caption(f"{len(df_filtered):,} registros en la selección actual")
