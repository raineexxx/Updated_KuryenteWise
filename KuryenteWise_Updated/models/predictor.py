"""Small-sample monthly usage forecast; rule-based statistics only."""
import numpy as np


def chronological(history):
    """Sort month entries, treating legacy month-only records as the current year."""
    from datetime import date
    return sorted((dict(h, year=int(h.get("year", date.today().year))) for h in history),
                  key=lambda h: (h["year"], int(h["month"])))


def _trend(values):
    if len(values) < 2:
        return float(values[-1]) if values else 0.0
    slope, intercept = np.polyfit(np.arange(len(values)), values, 1)
    return max(float(intercept + slope * len(values)), 0.0)


def _weighted(values):
    tail = np.asarray(values[-6:], dtype=float)
    weights = np.arange(1, len(tail) + 1, dtype=float)
    base = float(np.average(tail, weights=weights))
    if len(tail) < 3:
        return base
    recent_trend = _trend(tail[-3:]) - float(tail[-1])
    return max(0.0, base + 0.35 * recent_trend)


def _seasonal(values):
    # Seasonal naive is valid only after a full annual cycle.
    return max(float(values[-12]), 0.0)


def predict_next(history, appliance_est):
    hist = chronological(history)
    values = [float(h["kwh"]) for h in hist]
    if len(values) < 3:
        center = float(appliance_est) if not values else (float(appliance_est) + values[-1]) / 2
        spread = max(center * 0.2, 10.0)
        return {"value": center, "low": max(0.0, center - spread), "high": center + spread,
                "method": "Appliance estimate and available bills; wide indicative range", "mae": None}
    methods = {"Weighted recent average": _weighted}
    if len(values) >= 12:
        methods["Seasonal naive (same month last year)"] = _seasonal
    bt = backtest(hist)
    selected = min(methods, key=lambda name: bt.get(name, {}).get("MAE (kWh)", float("inf"))) if bt else "Weighted recent average"
    fn = methods[selected]
    value = fn(values)
    err = bt.get(selected, {}).get("MAE (kWh)") if bt else None
    spread = max(err or float(np.std(values[-min(6, len(values)):])) or value * 0.15, 10.0)
    return {"value": value, "low": max(0.0, value - spread), "high": value + spread,
            "method": selected, "mae": err}


def backtest(history):
    """Rolling-origin MAE for candidate models that have enough training history."""
    hist = chronological(history)
    values = [float(h["kwh"]) for h in hist]
    errors = {"Weighted recent average": [], "Seasonal naive (same month last year)": []}
    for i in range(3, len(values)):
        errors["Weighted recent average"].append(abs(_weighted(values[:i]) - values[i]))
        if i >= 12:
            errors["Seasonal naive (same month last year)"].append(abs(_seasonal(values[:i]) - values[i]))
    return {name: {"Months tested": len(errs), "MAE (kWh)": round(float(np.mean(errs)), 1)}
            for name, errs in errors.items() if errs}
