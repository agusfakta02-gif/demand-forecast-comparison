"""Generate SIMULATED monthly sales for 24 fictional products over 48 months."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(2027)
HERE = Path(__file__).parent
MONTHS = pd.period_range("2022-12", "2026-11", freq="M")
GROUPS = {  # category: (products, seasonal factor for Jan..Dec)
    "School": (["Notebook 38 Sheets", "Notebook 58 Sheets", "Pencil 2B", "Eraser Box", "Pencil Case", "Crayon 12 Colors"],
               [1.12, .92, .88, .85, .98, 1.45, 1.62, 1.08, .86, .82, .84, .95]),
    "Office": (["Copy Paper A4", "Ballpoint Pen", "Stapler", "Document Folder", "Whiteboard Marker", "Binder Clips"],
               [1.25, 1.05, 1.02, .95, .95, .98, 1.02, .98, .97, .95, .95, .93]),
    "Household": (["Battery AA", "Battery AAA", "LED Bulb", "Extension Cord", "Cutter Knife", "Flashlight"],
                  [1.05, 1.02, 1.12, 1.03, .96, .94, .95, .96, .95, .98, 1.02, 1.02]),
    "Gift": (["Gift Wrap", "Gift Bag", "Greeting Card", "Ribbon Pack", "Photo Frame", "Sticker Set"],
             [.90, 1.25, .92, .88, .95, 1.05, .95, .88, .85, .90, 1.02, 1.45]),
}
rows, n = [], 0
for cat, (names, season) in GROUPS.items():
    for name in names:
        n += 1
        level, growth = rng.lognormal(6, .55), rng.normal(.007, .005)
        for p in MONTHS:
            growth = .93 * growth + .07 * .006 + rng.normal(0, .003)   # growth speeds up and slows down
            level *= 1 + growth
            rows.append((f"P{n:02d}", name, cat, str(p), max(1, round(level * season[p.month - 1] * rng.normal(1, .08)))))
pd.DataFrame(rows, columns=["product_id", "product_name", "category", "month", "units_sold"]).to_csv(HERE / "data/monthly_sales.csv", index=False)
