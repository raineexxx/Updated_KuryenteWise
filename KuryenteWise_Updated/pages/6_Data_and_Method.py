"""Transparent description of KuryenteWise inputs, formula, validation and sources."""
import numpy as np
import pandas as pd
import streamlit as st
from utils.appliances import source_list
from utils.peers import _load, fit_aircon_duty, validation
from utils.theme import STRETCH, hero, source_cards

st.set_page_config(page_title="Data & Method", page_icon="📚", layout="wide")
hero("Data & Method", "See what information the system uses, how it calculates estimates and how we checked it.")
st.subheader("How much can you trust this?")
st.write("Treat appliance costs as estimates: wattages are typical assumptions, and only four dataset households include air-conditioning. Our 22-household convenience sample is not representative; five peso-derived records are excluded from peer comparisons. Short bill histories produce a wide statistical range, not a promise. The cooling studies provide useful context, but the Metro Manila benchmark is from 2004 and the Cebu study uses 1992 data.")

st.subheader("Forecast check on the main household series")
from validate_forecast import benchmark as forecast_benchmark
forecast_metrics = forecast_benchmark()
st.write("The supplied monthly workbook series has 14 months (Oct 2025–Nov 2026). The first 11 values were estimated from a bill chart (about ±10 kWh); only Sep–Nov 2026 are actual VECO readings. On those three actual months, the weighted recent-average method had MAE 31.1 kWh (3 checks). Seasonal naive had MAE 12.0 kWh (2 checks; it requires a prior-year month), so the app selects seasonal naive for this series. This is a tiny check, not evidence of reliable future accuracy.")
st.dataframe(pd.DataFrame([{"Method": k, "Actual months tested": v["n"], "MAE (kWh)": v["MAE kWh"]} for k,v in forecast_metrics.items()]), hide_index=True, **STRETCH)

st.subheader("Our dataset")
st.write("KuryenteWise uses a project dataset of 22 Cebu households for peer comparison and leave-one-out validation. It is a small convenience sample, not a representative survey of all Cebu households.")
quality = pd.DataFrame([
    {"Data quality label": "Bill-based (VECO)", "Households": 1, "How usage was obtained": "VECO bill meter readings"},
    {"Data quality label": "Derived from peso bill", "Households": 5, "How usage was obtained": "Bill amount divided by an assumed PHP 18/kWh rate"},
    {"Data quality label": "Interview-reported", "Households": 6, "How usage was obtained": "Tenant meter readings reported in interviews"},
    {"Data quality label": "Interview-reported (VECO rate)", "Households": 10, "How usage was obtained": "Tenant meter readings reported in interviews; bill cost uses VECO rate"},
])
st.dataframe(quality, hide_index=True, **STRETCH)
st.caption("The two interview-reported rows total 16 households. The five peso-derived records use an assumption and should be treated cautiously.")

st.subheader("Appliance estimate formula")
st.latex(r"\text{kWh/month} = \frac{\text{watts} \times \text{quantity} \times \text{hours/day} \times 30}{1000} \times \text{duty cycle}")
st.write("The formula estimates monthly energy from appliance power and daily usage. Dividing by 1,000 converts watt-hours to kilowatt-hours. The app applies a 30-day month and a fitted duty cycle of 0.47 only to non-inverter aircon entries. The four-household fit does not identify inverter status, so inverter AC uses 1.0 as a clearly flagged assumption rather than an unsupported fitted value; other appliances also use 1.0. The estimated bill is monthly kWh multiplied by the rate entered by the user.")
st.caption("Appliance wattages are typical assumptions unless the source register identifies a specific source. An appliance label or measured consumption is more accurate.")

st.subheader("Leave-one-out validation")
st.write("For each household, the system fits the aircon duty cycle on the other households and predicts the held-out household. The MAE columns below come directly from the same validation function used by `python validate.py`. RMSE and R-squared below are computed from those same held-out formula-plus-duty predictions.")
with st.spinner("Recalculating the project validation metrics…"):
    base_rows = validation()
    df = _load()
    subsets = [("All households", df), ("Without the 5 peso-derived households", df[df.data_quality != "Derived from peso bill"])]
    extra = {}
    for label, part in subsets:
        part = part.reset_index(drop=True)
        actual, pred = [], []
        for i in range(len(part)):
            train, target = part.drop(i), part.iloc[i]
            duty = fit_aircon_duty(train)
            actual.append(float(target.avg_kwh))
            pred.append(float(target.est_kwh - (1 - duty) * target.aircon_kwh_full))
        actual, pred = np.asarray(actual), np.asarray(pred)
        rmse = float(np.sqrt(np.mean((pred - actual) ** 2)))
        denom = float(np.sum((actual - actual.mean()) ** 2))
        r2 = float(1 - np.sum((pred - actual) ** 2) / denom) if denom else float("nan")
        extra[label] = {"Formula + duty, RMSE kWh": round(rmse, 1), "Formula + duty, R-squared": round(r2, 2)}
metrics = pd.DataFrame(base_rows)
metrics["Formula + duty, RMSE kWh"] = metrics["Households"].map(lambda label: extra[label]["Formula + duty, RMSE kWh"])
metrics["Formula + duty, R-squared"] = metrics["Households"].map(lambda label: extra[label]["Formula + duty, R-squared"])
st.dataframe(metrics.set_index("Households"), **STRETCH)
st.caption("MAE and RMSE are kWh/month errors (lower is better). R-squared compares held-out predictions with the overall actual values; values closer to 1 indicate a closer fit. These results are based on only 22 records (17 after excluding the 5 peso-derived records), so they do not guarantee future accuracy.")

st.subheader("Limits and interpretation")
st.markdown("""- The dataset is small and includes interview-reported readings without bill-photo proof.
- Five records convert peso bills to kWh using an assumed PHP 18/kWh rate.
- Appliance wattages are typical values, not measurements from each user’s appliance.
- The aircon duty cycle is fitted from only four households with aircon.
- The peer comparison describes similar rows in this dataset; it is not used as the user’s bill estimate.
- A user’s bill may also include taxes, adjustments, prior balances or fees not modeled by kWh × rate.""")

st.subheader("Where is this from? (S1–S9)")
st.caption("S8 Table 1 (PDF p. 11) reports 2004 national fan/AC benchmarks; pp. 14 and 20 describe fan use and constrained choices in selected Tondo households. S9 p. 183 discusses Cebu appliance-use patterns from 1992. These are historical context, not current targets. S3 p. 14 is not charted because its reported split is not confirmed to be electricity-only. S1 and S5 remain marked NOT YET saved.")
source_cards(source_list())