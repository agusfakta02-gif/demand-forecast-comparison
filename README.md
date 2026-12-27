# Which Demand Forecast Should a Buyer Trust?

**Three forecasting methods, 24 products, 12 months of testing.**

> All data in this project is simulated. Product names and volumes are fictional.

## Business problem
A distributor orders stock up to three months ahead. If the forecast is too high, cash sits in the warehouse. If it is too low, shelves are empty. The buyer needs to know which method misses least.

## Methods compared
| Method | How it works |
|---|---|
| Last year | Repeats the same month of last year |
| Top-down | Applies average yearly growth to the 3-month total, then splits it by month. I first worked this out by hand in Excel. |
| Holt-Winters | Statistical model that combines level, trend and season |

## How they were tested
Each method forecast three months at a time, in four rounds from December 2025 to November 2026. In every round it saw only the sales before those months, as a buyer would.

## Results
| Method | Forecast error | Bias |
|---|---|---|
| Last year | 11.3% | -7.1% |
| Top-down | 10.6% | +1.9% |
| **Holt-Winters** | **8.0%** | **+0.3%** |

*Forecast error = total units missed / total units sold. Bias = how far the total forecast is above or below total sales.*

![Forecast error by method](charts/error_by_method.png)
![Actual and forecast sales](charts/actual_vs_forecast.png)

- Holt-Winters had the lowest error in all four rounds and all four categories.
- Repeating last year's sales forecast 7.1% too little, because sales were growing.
- Top-down did better than last year overall, but worse for School and Household products.

## Recommendation
Use Holt-Winters as the main forecast and keep the top-down method as a quick check in Excel. Review products where the two differ widely before ordering.

## Limits
The simulated sales have a trend and a yearly season, which suits Holt-Winters. Real sales also move with promotions, price changes and stock-outs, so the test should be repeated on real data before use.

## Files
| File | Purpose |
|---|---|
| `forecast_comparison.xlsx` | Results, next 3 months, and an interactive top-down example |
| `forecast.py` | The three methods and the backtest |
| `generate_data.py` | Creates the simulated data |
| `build_workbook.py`, `make_charts.py` | Build the workbook and charts |

**Tools:** Python (pandas, statsmodels, matplotlib), Excel
