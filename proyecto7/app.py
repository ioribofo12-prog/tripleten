"""Dashboard de anuncios de vehículos (proyecto de Ciencia de Datos)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from analysis_utils import (
    by_type, filter_data, get_summary, load_data, missing_report,
    price_odometer_correlation, scatter_sample,
)

st.set_page_config(
    page_title="Vehicle Market | Jorge Bustos",
    page_icon="📊", layout="wide",
)

ROOT = Path(__file__).resolve().parent
PALETTE = ["#2563eb", "#0d9488", "#f59e0b", "#8b5cf6", "#64748b", "#db2777"]
LABELS = {
    "price": "Precio anunciado", "odometer": "Odómetro",
    "type": "Tipo de vehículo", "condition": "Condición", "fuel": "Combustible",
    "model": "Modelo", "listings": "Anuncios", "median_price": "Precio mediano",
    "valid_prices": "Precios válidos", "date_posted": "Fecha de publicación",
}


@st.cache_data
def get_data(path, mtime):
    # mtime invalida la caché si se modifica el archivo.
    return load_data(Path(path))


def number(value):
    return "Sin datos" if pd.isna(value) else f"{value:,.0f}"


def chart(fig):
    fig.update_layout(
        font=dict(size=13),
        margin=dict(l=8, r=8, t=46, b=8),
        legend_title_text="", height=370,
    )
    st.plotly_chart(fig, use_container_width=True)


st.title("Vehicle Market | Análisis de anuncios")
st.caption(
    "Jorge Luis Bustos Gonzalez · TripleTen · Análisis exploratorio histórico"
)
st.write(
    "Explora el precio anunciado, el odómetro y el tiempo de publicación "
    "para comparar segmentos de vehículos."
)

try:
    source = ROOT / "vehicles_us.csv"
    data = get_data(str(source), source.stat().st_mtime_ns)
except (OSError, ValueError, pd.errors.ParserError) as exc:
    st.error(f"No se pudo leer vehicles_us.csv: {exc}")
    st.stop()

st.sidebar.header("Filtros")
st.sidebar.caption("Una selección vacía incluye todas las categorías.")


def options(column):
    return sorted(data[column].dropna().unique().tolist())


types = st.sidebar.multiselect("Tipo de vehículo", options("type"))
conditions = st.sidebar.multiselect("Condición", options("condition"))
fuels = st.sidebar.multiselect("Combustible", options("fuel"))
valid_price = data["price"].dropna()
price_range = None
if not valid_price.empty:
    lo, hi = float(valid_price.min()), float(valid_price.max())
    if lo < hi:
        chosen = st.sidebar.slider(
            "Rango de precio anunciado", min_value=lo, max_value=hi,
            value=(lo, hi), format="%.0f",
        )
        if chosen != (lo, hi):
            price_range = chosen

filtered = filter_data(data, types, conditions, fuels, price_range)
if filtered.empty:
    st.warning("No hay anuncios para estos filtros. Cambia tu selección.")
    st.stop()

stats = get_summary(filtered)
st.caption(f"{len(filtered):,} de {len(data):,} anuncios del archivo original")
left, second, third, right = st.columns(4)
left.metric("Anuncios", number(stats["listings"]))
second.metric("Precio mediano", number(stats["price_median"]))
third.metric("Odómetro mediano", number(stats["odometer_median"]))
right.metric("Días publicados (mediana)", number(stats["days_median"]))

dates = filtered["date_posted"].dropna()
if not dates.empty:
    st.caption(
        f"Periodo de publicación: {dates.min():%d/%m/%Y} – {dates.max():%d/%m/%Y}. "
        "Precios y odómetro en las unidades originales del CSV."
    )

overview, compare, quality = st.tabs(
    ["Distribuciones y relación", "Comparación por tipo", "Calidad y datos"]
)

with overview:
    st.subheader("Distribución de precios y odómetro")
    c1, c2 = st.columns(2)
    for column, field, title in [
        (c1, "price", "Precio anunciado"),
        (c2, "odometer", "Lectura del odómetro"),
    ]:
        with column:
            values = filtered.dropna(subset=[field])
            if values.empty:
                st.info(f"No hay valores válidos de {title.lower()}.")
            else:
                cap = values[field].quantile(0.99)
                # Acotar visualmente la cola extrema, sin alterar indicadores.
                visible = values[values[field] <= cap]
                chart(px.histogram(
                    visible, x=field, nbins=35, title=title,
                    labels=LABELS, color_discrete_sequence=PALETTE,
                ))
                st.caption(
                    f"{len(visible):,} valores visibles; "
                    f"{len(values) - len(visible):,} por encima del P99 omitidos "
                    f"solo en la gráfica. {len(filtered) - len(values):,} faltantes."
                )

    st.subheader("Relación entre precio y odómetro")
    r, pairs = price_odometer_correlation(filtered)
    if pairs:
        st.metric("Correlación de Pearson", "No definida" if pd.isna(r) else f"{r:.3f}")
        st.caption(
            f"Calculada con {pairs:,} pares completos. "
            "La correlación no implica causalidad."
        )
        sample = scatter_sample(filtered).copy()
        sample["condition"] = sample["condition"].fillna("Sin dato")
        chart(px.scatter(
            sample, x="odometer", y="price", color="condition",
            hover_data=["model", "model_year", "type"],
            opacity=0.58, labels=LABELS,
            color_discrete_sequence=PALETTE, title="Precio frente al odómetro",
        ))
        st.caption(f"{len(sample):,} anuncios dibujados (muestra reproducible de hasta 4,000).")
    else:
        st.info("No hay pares completos de precio y odómetro.")

with compare:
    st.subheader("Anuncios y precio mediano por segmento")
    segments = by_type(filtered)
    segments["type"] = segments["type"].fillna("Sin dato")
    c1, c2 = st.columns(2)
    with c1:
        chart(px.bar(
            segments.sort_values("listings"), x="listings", y="type",
            orientation="h", labels=LABELS, title="Volumen de publicaciones",
            color_discrete_sequence=[PALETTE[0]],
        ))
    with c2:
        ranked = segments.dropna(subset=["median_price"]).sort_values("median_price")
        if ranked.empty:
            st.info("No hay precios válidos para comparar.")
        else:
            chart(px.bar(
                ranked, x="median_price", y="type", orientation="h",
                hover_data=["valid_prices"], labels=LABELS,
                title="Mediana por tipo",
                color_discrete_sequence=[PALETTE[1]],
            ))
    st.dataframe(
        segments.rename(columns=LABELS), hide_index=True, use_container_width=True
    )
    st.caption(
        "Compara la mediana junto con el tamaño del grupo; "
        "los segmentos pequeños pueden ser menos representativos."
    )

with quality:
    st.subheader("Completitud de la selección")
    report = missing_report(filtered)
    report["percent"] = report["percent"].round(2)
    st.dataframe(
        report.rename(columns={
            "column": "Variable", "missing": "Sin dato", "percent": "% sin dato",
        }),
        hide_index=True, use_container_width=True,
    )
    st.caption(
        "Los faltantes numéricos no se imputan. No se eliminan anuncios completos "
        "por tener una variable ausente; cada métrica usa los valores disponibles."
    )
    st.subheader("Explorar registros")
    st.dataframe(filtered, hide_index=True, use_container_width=True)
    st.download_button(
        "Descargar selección (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="vehicle_market_selection.csv",
        mime="text/csv",
    )

st.divider()
st.caption(
    "Proyecto educativo · Datos históricos de anuncios, no ventas confirmadas. "
    "No representa precios actuales ni predice valores futuros."
)
