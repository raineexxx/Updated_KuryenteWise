"""Our OWN dataset (data/households.csv: 22 households in Cebu) used for two things:
  1. peer comparison and "households like yours" (kNN, written by hand, no generative AI), and
  2. validation of the appliance formula (leave-one-out), see validation() and validate.py.

Columns: avg_kwh = average monthly kWh from bills/meter readings (the "truth");
est_kwh = appliance estimate at 100% duty cycle; aircon_kwh_full = the aircon part of est_kwh;
data_quality = how avg_kwh was obtained (see docs/data/KuryenteWise_real_household_data.xlsx).
The kNN is NOT used for the bill estimate: in our validation it is less accurate than the plain
appliance formula (see validation()), so it is shown only as "households like yours"."""
from pathlib import Path

import numpy as np
import pandas as pd

_CSV = Path(__file__).resolve().parents[1] / "data" / "households.csv"


def _load():
    return pd.read_csv(_CSV)


def compare(kwh):
    # Peso-derived records are especially uncertain and skew the comparison high.
    df = _load()
    df = df[df.data_quality != "Derived from peso bill"].reset_index(drop=True)
    return {"n": len(df), "percentile": float((df.avg_kwh < kwh).mean() * 100),
            "median": float(df.avg_kwh.median()), "nearest": df.iloc[(df.avg_kwh - kwh).abs().argsort()[:3]]}


# ---- kNN on appliance features (k-Nearest Neighbors, written by hand, no generative AI) ----
FEAT = ["est_kwh", "fans", "fridge", "aircon", "heater_kettle"]


def features(apps):
    names = [(a["name"].lower(), a["qty"]) for a in apps]

    def c(keys):
        return sum(q for n, q in names if any(k in n for k in keys))
    est = sum(a["watts"] * a["qty"] * a["hours"] * 30 / 1000 for a in apps)  # 100% duty, same scale as the CSV
    return [est, c(["fan"]), min(c(["refrigerator"]), 1), min(c(["aircon"]), 1), min(c(["heater", "kettle"]), 1)]


def _scale(df):
    mu, sd = df[FEAT].mean(), df[FEAT].std().replace(0, 1)
    return mu, sd, ((df[FEAT] - mu) / sd).values


def knn(apps, k=3):
    """The k households in our dataset with the most similar appliances (for comparison only)."""
    df = _load()
    df = df[df.data_quality != "Derived from peso bill"].reset_index(drop=True)
    mu, sd, X = _scale(df)
    q = (np.array(features(apps)) - mu.values) / sd.values
    near = df.iloc[np.sqrt(((X - q) ** 2).sum(1)).argsort()[:k]]
    return {"n": len(df), "similar_avg_kwh": float(near.avg_kwh.mean()), "nearest": near}


# ---- Validation ----
def fit_aircon_duty(df):
    """Least squares: actual - other appliances = duty x aircon_kWh(100%), over households with an aircon."""
    s = df[df.aircon_kwh_full > 0]
    if len(s) < 2:
        return 1.0
    others = s.est_kwh - s.aircon_kwh_full
    d = float((s.aircon_kwh_full * (s.avg_kwh - others)).sum() / (s.aircon_kwh_full ** 2).sum())
    return min(max(d, 0.1), 1.0)


def _validate_subset(df, label, k=3):
    df = df.reset_index(drop=True)
    raw, duty, knn_e, base, pct = [], [], [], [], []
    adj_all = []
    for i in range(len(df)):
        tr, t = df.drop(i), df.iloc[i]
        d = fit_aircon_duty(tr)                       # fitted WITHOUT household i
        est = t.est_kwh - (1 - d) * t.aircon_kwh_full
        raw.append(abs(t.est_kwh - t.avg_kwh))
        duty.append(abs(est - t.avg_kwh))
        pct.append(abs(est - t.avg_kwh) / t.avg_kwh * 100)
        adj_all.append(est)
        mu, sd, Xtr = _scale(tr)                      # kNN scaled on the training households only
        q = (df.loc[[i], FEAT].values[0] - mu.values) / sd.values
        near = tr.iloc[np.sqrt(((Xtr - q) ** 2).sum(1)).argsort()[:k]]
        knn_e.append(abs(near.avg_kwh.mean() - t.avg_kwh))
        base.append(abs(tr.avg_kwh.mean() - t.avg_kwh))
    m = lambda v: round(float(np.mean(v)), 1)
    return {"Households": label, "n": len(df),
            "Formula only, MAE kWh": m(raw), "Formula + aircon duty, MAE kWh": m(duty),
            "kNN (k=3), MAE kWh": m(knn_e), "Average of the others, MAE kWh": m(base),
            "Formula + duty, MAPE %": m(pct),
            "Correlation r (formula + duty vs actual)": round(float(np.corrcoef(adj_all, df.avg_kwh)[0, 1]), 2)}


def validation():
    """Leave-one-out validation on our own households. Lower MAE = better. Returns a list of rows."""
    df = _load()
    meter = df[df.data_quality != "Derived from peso bill"]
    return [_validate_subset(df, "All households"),
            _validate_subset(meter, "Without the 5 peso-derived households")]
