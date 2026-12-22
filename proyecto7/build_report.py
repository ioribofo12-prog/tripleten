"""Reproduce los resultados estáticos usados en el README desde el CSV."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analysis_utils import (
    load_data, by_type, missing_report, get_summary, price_odometer_correlation,
)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)
data = load_data(ROOT / "vehicles_us.csv")
segments = by_type(data)
quality = missing_report(data)
summary = get_summary(data)
correlation, complete_pairs = price_odometer_correlation(data)
profile = {
    "rows": len(data),
    "columns": len(data.columns),
    "date_start": data["date_posted"].min().strftime("%Y-%m-%d"),
    "date_end": data["date_posted"].max().strftime("%Y-%m-%d"),
    "duplicate_rows": int(data.duplicated().sum()),
    "price_median": float(summary["price_median"]),
    "odometer_median_valid": float(summary["odometer_median"]),
    "days_listed_median": float(summary["days_median"]),
    "pearson_price_odometer_complete_pairs": complete_pairs,
    "pearson_price_odometer": float(correlation),
    "source_note": "Historical US vehicle listings; original CSV units, not completed sales.",
}
(OUT / "summary.json").write_text(
    json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
)
segments.to_csv(OUT / "vehicles_by_type.csv", index=False)
quality.to_csv(OUT / "missing_values.csv", index=False, float_format="%.2f")

top = segments.head(5).iloc[::-1]
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "text.color": "#142739", "axes.labelcolor": "#475569",
    "xtick.color": "#475569", "ytick.color": "#475569",
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.spines.left": False, "axes.spines.bottom": False,
})
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.15), dpi=120)
fig.patch.set_facecolor("#f4f8fc")
for ax in (a, b):
    ax.set_facecolor("#f4f8fc")
    ax.grid(axis="x", color="#dce5ef", linewidth=.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
a.barh(top["type"], top["listings"], color="#2563eb", height=.62)
b.barh(top["type"], top["median_price"], color="#0d9488", height=.62)
for ax, field, offset, xmax in [
    (a, "listings", 280, 16000), (b, "median_price", 350, 18500)
]:
    for index, value in enumerate(top[field]):
        ax.text(value + offset, index, f"{value:,.0f}", va="center",
                fontsize=10, fontweight="bold")
    ax.set_xlim(0, xmax)
    ax.set_xticklabels([])
a.set_title("Número de anuncios", loc="left", fontweight="bold", pad=12)
b.set_title("Precio mediano por segmento", loc="left", fontweight="bold", pad=12)
fig.text(.07, .94, "Vehicle Market | 51,525 anuncios históricos",
         fontweight="bold", fontsize=16)
fig.text(.07, .875, "Los cinco segmentos con mayor volumen · 2018–2019",
         fontsize=10, color="#475569")
fig.text(.07, .035,
         "Precio en unidades originales del CSV; no corresponde a ventas confirmadas.",
         fontsize=9, color="#475569")
fig.subplots_adjust(left=.12, right=.95, bottom=.12, top=.78, wspace=.4)
fig.savefig(OUT / "market_overview.png", facecolor=fig.get_facecolor())
plt.close(fig)
