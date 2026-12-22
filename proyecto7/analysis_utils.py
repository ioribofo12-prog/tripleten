"""Funciones independientes de Streamlit para explorar anuncios de vehículos."""
from pathlib import Path

import pandas as pd

REQUIRED = {
    "price", "odometer", "days_listed", "model_year", "model",
    "type", "condition", "fuel", "transmission", "date_posted",
}
NUMERIC = ("price", "odometer", "days_listed", "model_year")
CATEGORICAL = ("type", "condition", "fuel", "transmission", "model")


def load_data(path: Path) -> pd.DataFrame:
    """Lee el CSV original sin cambiar sus archivos ni imputar datos."""
    raw = pd.read_csv(path)
    return prepare_data(raw)


def prepare_data(raw: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED.difference(raw.columns)
    if missing:
        raise ValueError("Faltan columnas: " + ", ".join(sorted(missing)))
    df = raw.copy()
    for column in NUMERIC:
        df[column] = pd.to_numeric(df[column], errors="coerce")
        df[column] = df[column].where(
            df[column].abs() != float("inf")
        )
    for column in ("price", "model_year"):
        df[column] = df[column].where(df[column] > 0)
    for column in ("odometer", "days_listed"):
        df[column] = df[column].where(df[column] >= 0)
    for column in CATEGORICAL:
        df[column] = df[column].astype("string").str.strip()
        df[column] = df[column].replace("", pd.NA)
    df["date_posted"] = pd.to_datetime(df["date_posted"], errors="coerce")
    return df


def filter_data(df, types=(), conditions=(), fuels=(), price_range=None):
    """Una selección vacía de categorías equivale a todos los valores."""
    result = df
    for column, selected in (
        ("type", types), ("condition", conditions), ("fuel", fuels)
    ):
        if selected:
            result = result[result[column].isin(selected)]
    if price_range is not None:
        result = result[result["price"].between(*price_range)]
    return result.copy()


def get_summary(df):
    """Medianas sobre valores válidos; nunca usa ceros para imputar faltantes."""
    return {
        "listings": len(df),
        "price_median": df["price"].median(),
        "odometer_median": df["odometer"].median(),
        "days_median": df["days_listed"].median(),
    }


def by_type(df):
    """Volumen, tamaño de muestra válida y mediana de precio por segmento."""
    return (
        df.groupby("type", dropna=False)
        .agg(listings=("price", "size"), valid_prices=("price", "count"),
             median_price=("price", "median"))
        .sort_values("listings", ascending=False)
        .reset_index()
    )


def missing_report(df):
    """Información de completitud en los datos usados para el análisis."""
    n = len(df)
    result = df.isna().sum().rename("missing").to_frame()
    result["percent"] = (100 * result["missing"] / n) if n else 0.0
    return result.sort_values("missing", ascending=False).reset_index(names="column")


def price_odometer_correlation(df):
    pairs = df[["price", "odometer"]].dropna()
    if len(pairs) < 2 or pairs.nunique().min() < 2:
        return float("nan"), len(pairs)
    return pairs["price"].corr(pairs["odometer"]), len(pairs)


def scatter_sample(df, limit=4000):
    """Muestra reproducible solo para dibujar; las métricas usan todos los datos."""
    pairs = df.dropna(subset=["price", "odometer"])
    if len(pairs) > limit:
        return pairs.sample(n=limit, random_state=42)
    return pairs.copy()
