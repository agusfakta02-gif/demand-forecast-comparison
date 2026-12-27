"""Compare three forecasting methods with a rolling backtest, then forecast the next 3 months."""
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

warnings.filterwarnings("ignore")
HERE = Path(__file__).parent
H = 3                              # months ahead
ORIGINS = [36, 39, 42, 45]         # months of history known in each round

def last_year(y):
    """Repeat the same months of last year."""
    return y[-12:-12 + H].astype(float)

def top_down(y):
    """Forecast the 3-month total from average yearly growth, then split it by each month's average share."""
    q = np.array([y[len(y) - 12 * k: len(y) - 12 * k + H] for k in (3, 2, 1)], float)   # same 3 months, 3 years
    total = q.sum(axis=1)
    growth = np.mean(total[1:] / total[:-1] - 1)
    share = (q / total[:, None]).mean(axis=0)
    return total[-1] * (1 + growth) * share

def holt_winters(y):
    """Exponential smoothing with additive trend and multiplicative season."""
    return np.asarray(ExponentialSmoothing(y.astype(float), trend="add", seasonal="mul", seasonal_periods=12).fit().forecast(H))

METHODS = {"last_year": last_year, "top_down": top_down, "holt_winters": holt_winters}

if __name__ == "__main__":
    df = pd.read_csv(HERE / "data/monthly_sales.csv")
    months = sorted(df.month.unique())
    nxt = [str(p) for p in pd.period_range(pd.Period(months[-1], "M") + 1, periods=H, freq="M")]
    test, future = [], []
    for (pid, name, cat), g in df.groupby(["product_id", "product_name", "category"]):
        y = g.sort_values("month").units_sold.to_numpy()
        for r, o in enumerate(ORIGINS, 1):
            f = {m: fn(y[:o]) for m, fn in METHODS.items()}          # only sees data before the test months
            for h in range(H):
                test.append([pid, name, cat, r, months[o + h], y[o + h]] + [round(f[m][h]) for m in METHODS])
        f = {m: fn(y) for m, fn in METHODS.items()}
        for h in range(H):
            future.append([pid, name, cat, nxt[h]] + [round(f[m][h]) for m in METHODS])
    base = ["product_id", "product_name", "category"]
    t = pd.DataFrame(test, columns=base + ["round", "month", "actual", *METHODS]); t.to_csv(HERE / "data/backtest.csv", index=False)
    pd.DataFrame(future, columns=base + ["month", *METHODS]).to_csv(HERE / "data/next_3_months.csv", index=False)
    err = lambda d: pd.Series({m: (d[m] - d.actual).abs().sum() / d.actual.sum() for m in METHODS})
    print("ERROR", err(t).round(4).to_dict())
    print("BIAS", {m: round((t[m].sum() / t.actual.sum() - 1), 4) for m in METHODS})
    print(t.groupby("category").apply(err).round(3)); print(t.groupby("round").apply(err).round(3))
    print("best per product", t.groupby("product_id").apply(err).idxmin(axis=1).value_counts().to_dict())
