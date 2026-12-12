"""Reproduce the validation numbers used in the report:  python validate.py
Leave-one-out on our own dataset (data/households.csv). No generative AI, only numpy/pandas."""
import pandas as pd

from utils.appliances import AIRCON_DUTY
from utils.peers import _load, fit_aircon_duty, validation

if __name__ == "__main__":
    df = _load()
    print(f"Households: {len(df)}  |  aircon duty fitted on all: {fit_aircon_duty(df):.2f}  |  used in app: {AIRCON_DUTY}")
    print(df.groupby("data_quality").avg_kwh.agg(["count", "mean"]).round(1).to_string(), "\n")
    print(pd.DataFrame(validation()).T.to_string())
