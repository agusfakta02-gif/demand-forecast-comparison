"""Build the Excel workbook. Errors and summaries are live formulas; Holt-Winters forecasts come from Python."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

HERE = Path(__file__).parent
t = pd.read_csv(HERE/"data/backtest.csv"); fut = pd.read_csv(HERE/"data/next_3_months.csv"); s = pd.read_csv(HERE/"data/monthly_sales.csv")
wb = Workbook(); S = wb.active; S.title = "Summary"
X = wb.create_sheet("Top-Down Example"); N = wb.create_sheet("Next 3 Months"); B = wb.create_sheet("Backtest"); D = wb.create_sheet("Sales History")
F = lambda **k: Font(name="Arial", size=k.pop("size", 10), **k)
HEAD = PatternFill("solid", fgColor="1F3A5F"); line = Border(bottom=Side(style="thin", color="D9D9D9")); INT = "#,##0"; PC = "0.0%"
for ws in wb: ws.sheet_view.showGridLines = False
def header(ws, r, names):
    for i, n in enumerate(names, 1):
        c = ws.cell(r, i, n); c.font = F(bold=True, color="FFFFFF"); c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="left" if i == 1 else "center")
    ws.row_dimensions[r].height = 32
def put(ws, r, vals, fmt=None, bold=False):
    for i, v in enumerate(vals, 1):
        c = ws.cell(r, i, v); c.font = F(bold=bold); c.border = line
        if fmt and fmt[i-1]: c.number_format = fmt[i-1]
def widths(ws, w):
    for i, x in enumerate(w, 1): ws.column_dimensions[L(i)].width = x
def title(ws, a, b):
    ws["A1"] = a; ws["A1"].font = F(bold=True, size=15); ws["A2"] = b; ws["A2"].font = F(color="666666")

w = s.pivot(index=["product_id", "product_name", "category"], columns="month", values="units_sold").reset_index()
header(D, 1, ["Product ID", "Product", "Category"]+list(w.columns[3:]))
for r, row in enumerate(w.itertuples(index=False), 2): put(D, r, list(row), [None]*3+[INT]*48)
D.freeze_panes = "D2"; widths(D, [11, 22, 12]+[9]*48)

header(B, 1, ["Product ID", "Product", "Category", "Round", "Month", "Actual", "Last year", "Top-down", "Holt-Winters", "Miss: last year", "Miss: top-down", "Miss: Holt-Winters"])
for r, row in enumerate(t.itertuples(index=False), 2):
    put(B, r, list(row)+[f"=ABS({c}{r}-F{r})" for c in "GHI"], [None]*5+[INT]*7)
n = len(t)+1; B.freeze_panes = "C2"; B.auto_filter.ref = f"A1:L{n}"; widths(B, [11, 22, 12, 8, 10]+[11]*7)

title(N, "Forecast for the next 3 months", "Units. Holt-Winters is the recommended forecast because it had the lowest error in the test.")
header(N, 4, ["Product ID", "Product", "Category", "Month", "Last year", "Top-down", "Holt-Winters"])
for r, row in enumerate(fut.itertuples(index=False), 5): put(N, r, list(row), [None]*4+[INT]*3)
N.freeze_panes = "C5"; N.auto_filter.ref = f"A4:G{4+len(fut)}"; widths(N, [11, 22, 12, 11, 12, 12, 14])

title(X, "How the top-down method works", "Choose a product in the yellow cell. Everything below recalculates.")
X["A4"] = "Product"; X["A4"].font = F(bold=True); X["B4"] = "Notebook 38 Sheets"; X["B4"].font = F(color="0000FF"); X["B4"].fill = PatternFill("solid", fgColor="FFF9D6")
dv = DataValidation(type="list", formula1="'Sales History'!$B$2:$B$25"); X.add_data_validation(dv); dv.add("B4")
header(X, 6, ["Month", "2023/24", "2024/25", "2025/26", "Average share", "Forecast 2026/27"])
get = lambda col: f"=INDEX('Sales History'!${col}$2:${col}$25,MATCH($B$4,'Sales History'!$B$2:$B$25,0))"
first = [L(4+12*k) for k in (1, 2, 3)]                       # December columns
for i, m in enumerate(["December", "January", "February"]):
    r = 7+i
    put(X, r, [m]+[get(L(4+12*k+i)) for k in (1, 2, 3)]+[f"=AVERAGE(B{r}/B$10,C{r}/C$10,D{r}/D$10)", f"=F$10*E{r}"], [None, INT, INT, INT, PC, INT])
put(X, 10, ["Total", "=SUM(B7:B9)", "=SUM(C7:C9)", "=SUM(D7:D9)", "=SUM(E7:E9)", "=D10*(1+F11)"], [None, INT, INT, INT, PC, INT], True)
put(X, 11, ["Growth", None, "=C10/B10-1", "=D10/C10-1", "Average", "=AVERAGE(C11:D11)"], [None, None, PC, PC, None, PC])
for r, v in enumerate(["1. Add up the same three months in each past year.", "2. Take the average yearly growth and apply it to the latest total.", "3. Split the total using each month's average share."], 13):
    X.cell(r, 1, v).font = F()
widths(X, [14, 22, 12, 12, 15, 18])

title(S, "Which forecast should the buyer trust?", "Simulated data: 24 products, tested on 12 months (December 2025 to November 2026) in 4 rounds of 3 months.")
rg = lambda c: f"Backtest!${c}$2:${c}${n}"
header(S, 4, ["Method", "Forecast error", "Bias", None, "How it works"])
for r, (m, f, e, d) in enumerate([("Last year", "G", "J", "Repeats the same month of last year"), ("Top-down", "H", "K", "Average yearly growth on the 3-month total, then split by month"),
                               ("Holt-Winters", "I", "L", "Statistical model with level, trend and season")], 5):
    put(S, r, [m, f"=SUM({rg(e)})/SUM({rg('F')})", f"=SUM({rg(f)})/SUM({rg('F')})-1", None, d], [None, PC, '+0.0%;-0.0%;0.0%', None, None])
def block(r0, name, col, keys, labels):
    header(S, r0, [name, "Last year", "Top-down", "Holt-Winters"])
    for r, (k, lab) in enumerate(zip(keys, labels), r0+1):
        put(S, r, [lab]+[f'=SUMIFS({rg(e)},{rg(col)},"{k}")/SUMIFS({rg("F")},{rg(col)},"{k}")' for e in "JKL"], [None, PC, PC, PC])
    return r0+len(keys)+2
r = block(9, "Error by category", "C", ["School", "Office", "Household", "Gift"], ["School", "Office", "Household", "Gift"])
r = block(r, "Error by round", "D", [1, 2, 3, 4], ["Dec 2025 - Feb 2026", "Mar - May 2026", "Jun - Aug 2026", "Sep - Nov 2026"])
for v in ["Forecast error = total units missed / total units sold. Lower is better.", "Bias = total forecast / total sales - 1. Negative means the method forecasts too little.",
          "In every round, each method saw only the sales before the test months.", "The simulated sales have a trend and a yearly season, which suits Holt-Winters. Real sales can be less regular.",
          "Holt-Winters forecasts were calculated in Python (forecast.py) and pasted as values."]:
    S.cell(r, 1, v).font = F(color="444444"); r += 1
widths(S, [24, 15, 15, 15, 60])
for ws in wb:
    ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(HERE/"forecast_comparison.xlsx")
