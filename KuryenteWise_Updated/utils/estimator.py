"""Appliance-based estimate: Monthly kWh = watts x qty x hours/day x days / 1000 x duty cycle.
The formula is the DOE PELP Code of Practice (power input x daily operating hours x 30); the duty cycle
(aircon only, see utils/appliances.py) corrects for a compressor that cycles on and off."""
import pandas as pd

from utils.appliances import duty_for


def appliance_kwh(watts: float, qty: int, hours_per_day: float, days: int = 30, name: str | None = None) -> float:
    return (watts * qty * hours_per_day * days * duty_for(name)) / 1000.0


def build_table(appliances: list[dict], rate: float, days: int = 30) -> pd.DataFrame:
    rows = []
    for a in appliances:
        kwh = appliance_kwh(a["watts"], a["qty"], a["hours"], days, a["name"])
        rows.append({"Appliance": a["name"], "Watts": a["watts"], "Qty": a["qty"],
                     "Hours/day": a["hours"], "Duty cycle": duty_for(a["name"]),
                     "kWh/month": round(kwh, 2), "PHP/hour": round(a["watts"] * a["qty"] / 1000 * rate * duty_for(a["name"]), 2),
                     "Cost (PHP)": round(kwh * rate, 2)})
    return pd.DataFrame(rows)


def total_kwh(appliances: list[dict], days: int = 30) -> float:
    return sum(appliance_kwh(a["watts"], a["qty"], a["hours"], days, a["name"]) for a in appliances)
