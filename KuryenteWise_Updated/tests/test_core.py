import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from utils.appliances import duty_for
from utils.estimator import appliance_kwh
from models.predictor import chronological, predict_next, backtest
from utils.peers import compare
from utils.i18n import LANGS, T, EMPTY_TEXT


def test_appliance_formula_and_inverter_assumption():
    assert appliance_kwh(100, 1, 10, name="lamp") == 30
    assert duty_for("Aircon (1.0 HP window)") == 0.47
    assert duty_for("Aircon (1.5 HP inverter)") == 1.0


def test_history_sorts_across_year_boundary_and_accepts_legacy():
    items = [{"year": 2026, "month": 1, "kwh": 2}, {"year": 2025, "month": 12, "kwh": 1}]
    sorted_items = chronological(items)
    assert [(x["year"], x["month"]) for x in sorted_items] == [(2025, 12), (2026, 1)]
    assert chronological([{"month": 3, "kwh": 1}])[0]["month"] == 3


def test_forecast_short_and_twelve_month_histories():
    assert predict_next([], 100)["low"] < 100 < predict_next([], 100)["high"]
    assert predict_next([{"year": 2025, "month": m, "kwh": 100} for m in (1, 2)], 100)["value"] >= 0
    year = [{"year": 2025 if m <= 12 else 2026, "month": (m - 1) % 12 + 1, "kwh": 100 + m}
            for m in range(1, 13)]
    f = predict_next(year, 100)
    assert f["value"] >= 0 and f["high"] >= f["low"]
    assert backtest(year)


def test_compare_percentile_is_less_than_direction():
    result = compare(0)
    assert result["percentile"] == 0
    assert result["n"] > 0


def test_translation_entries_have_all_three_languages():
    assert len(LANGS) == 3
    assert all(len(v) == 3 for v in T.values())
    assert all(len(v) == 3 for v in EMPTY_TEXT.values())


def test_main_household_candidate_backtest():
    from validate_forecast import benchmark
    result = benchmark()
    assert result["Seasonal naive"]["n"] == 2
    assert result["Seasonal naive"]["MAE kWh"] == 12.0
    assert result["Weighted recent average"]["MAE kWh"] == 31.1


def test_fan_advice_does_not_assume_fan_can_be_switched_off():
    import pandas as pd
    from utils.advisor import _fallback_tips
    table = pd.DataFrame([{"Appliance": "Ceiling fan", "kWh/month": 60, "Cost (PHP)": 900,
                           "Hours/day": 24, "PHP/hour": 1.25}])
    text = _fallback_tips(table, 15, "English")
    assert "does not assume you can switch it off" in text
    assert "use it 20% less" not in text
