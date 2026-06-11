import streamlit as st
import plotly.express as px
import pandas as pd


def render(df: pd.DataFrame) -> None:
    st.subheader("Estadística de Procedimientos")

    if df.empty:
        st.info("No hay datos para los filtros seleccionados.")
        return

    if "PROCEDIMIENTO" in df.columns:
        tabla = (
            df.groupby("PROCEDIMIENTO", as_index=False)
            .agg(Atenciones=("PROCEDIMIENTO", "count"), Total_Facturado=("VALOR", "sum"))
            .sort_values("Atenciones", ascending=False)
        )
        tabla["Total_Facturado"] = tabla["Total_Facturado"].map("${:,.0f}".format)
        st.dataframe(tabla, use_container_width=True, hide_index=True)

    if "CATEGORIA" in df.columns:
        st.markdown("**Atenciones por Categoría**")
        chart = (
            df.groupby("CATEGORIA", as_index=False)
            .size()
            .rename(columns={"size": "Atenciones"})
            .sort_values("Atenciones", ascending=False)
        )
        fig = px.bar(
            chart, x="CATEGORIA", y="Atenciones",
            color="CATEGORIA", height=350,
            color_discrete_sequence=px.colors.qualitative.Safe,
        )
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Atenciones",
                          margin=dict(t=20, b=40))
        st.plotly_chart(fig, use_container_width=True)

    if "MEDICO TRATANTE" in df.columns:
        st.markdown("**Facturación por Médico**")
        chart2 = (
            df.groupby("MEDICO TRATANTE", as_index=False)
            .agg(Total=("VALOR", "sum"), Atenciones=("VALOR", "count"))
            .sort_values("Total", ascending=False)
        )
        fig2 = px.bar(
            chart2, x="MEDICO TRATANTE", y="Total",
            height=350, text_auto=".2s",
            color_discrete_sequence=["#4C78A8"],
        )
        fig2.update_layout(xaxis_title="", yaxis_title="Total Facturado ($)",
                           margin=dict(t=20, b=60))
        st.plotly_chart(fig2, use_container_width=True)
