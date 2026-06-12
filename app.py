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
    page_title="Producción Clínica",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .stTabs [data-baseweb="tab"] { font-size: 15px; font-weight: 500; padding: 8px 20px; }
    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    section[data-testid="stSidebar"] { background: #f8fafc; }
    div[data-testid="stFileUploader"] label { font-size: 14px; }
</style>
""", unsafe_allow_html=True)

# --- Session state ---
if "df" not in st.session_state:
    st.session_state.df = None
if "file_info" not in st.session_state:
    st.session_state.file_info = None
if "filters" not in st.session_state:
    st.session_state.filters = {}


def _clear_filters():
    for col in CHAINED_FILTERS + INDEPENDENT_FILTERS:
        st.session_state.pop(f"f_{col}", None)
    st.session_state.pop("patient_selectbox", None)
    st.session_state.filters = {}


# --- Sidebar ---
with st.sidebar:
    st.markdown("### Producción Clínica")
    st.markdown("<div style='margin-bottom:12px'></div>", unsafe_allow_html=True)

    uploaded = st.file_uploader("Cargar Excel de producción", type=["xlsx", "xls"])

    if uploaded:
        df_loaded, err = load_excel(uploaded)
        if err:
            st.error(err)
        else:
            st.session_state.df = df_loaded
            st.session_state.file_info = {
                "name": uploaded.name,
                "loaded_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "rows": len(df_loaded),
            }
            _clear_filters()

    if st.session_state.file_info:
        info = st.session_state.file_info
        st.markdown(
            f"""
            <div style="background:#eef4fb;border-radius:8px;padding:10px 14px;margin:10px 0 4px">
                <div style="font-size:13px;font-weight:600;color:#1a3a5c">{info['name']}</div>
                <div style="font-size:11px;color:#888;margin-top:3px">
                    {info['rows']:,} registros · {info['loaded_at']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if st.session_state.df is not None:
        df = st.session_state.df
        selected: dict = st.session_state.filters

        st.divider()

        active_count = sum(1 for v in selected.values() if v != ALL_OPTION)
        if active_count:
            st.markdown(f"**Filtros** &nbsp;<span style='background:#1f77b4;color:white;border-radius:10px;padding:1px 8px;font-size:12px'>{active_count}</span>", unsafe_allow_html=True)
        else:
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

        if active_count > 0:
            st.markdown("<div style='margin-top:8px'></div>", unsafe_allow_html=True)
            if st.button("Limpiar filtros", use_container_width=True):
                _clear_filters()
                st.rerun()

# --- Main ---
if st.session_state.df is None:
    st.markdown("## Dashboard de Producción Clínica")
    st.markdown(
        """
        <div style="background:#f0f7ff;border-radius:10px;padding:20px 24px;
                    max-width:480px;margin-top:12px;border-left:4px solid #1f77b4">
            <b>Para comenzar:</b><br><br>
            1. Abrí el panel lateral con la flecha &nbsp;›&nbsp; de la izquierda<br>
            2. Cargá el Excel de producción<br>
            3. Explorá los datos con los filtros
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

df_filtered = apply_filters(st.session_state.df, st.session_state.filters)

# Active filter chips
active_filters = {k: v for k, v in st.session_state.filters.items() if v != ALL_OPTION}
if active_filters:
    chips = "&nbsp;&nbsp;·&nbsp;&nbsp;".join(
        f"<span style='background:#eef4fb;border-radius:4px;padding:2px 8px;"
        f"font-size:12px;color:#1a3a5c'><b>{k.title()}:</b> {v}</span>"
        for k, v in active_filters.items()
    )
    st.markdown(f"<div style='margin-bottom:12px'>{chips}</div>", unsafe_allow_html=True)

kpis.render(df_filtered)
st.divider()

tab_stats, tab_paciente = st.tabs(["Estadística", "Historial por Paciente"])

with tab_stats:
    estadistica.render(df_filtered)

with tab_paciente:
    paciente.render(df_filtered)

st.divider()
col_dl, col_info = st.columns([1, 5])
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
