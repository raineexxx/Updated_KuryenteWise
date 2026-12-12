"""Rolling-origin comparison on the supplied main-household monthly series."""
from pathlib import Path
import pandas as pd
from models.predictor import _weighted, _seasonal

CSV = Path(__file__).resolve().parent / "data" / "main_household_monthly.csv"

def benchmark():
    df = pd.read_csv(CSV)
    values = df.kwh.astype(float).tolist()
    actual_indices = [i for i, x in enumerate(df.data_quality) if x == "VECO bill actual"]
    errors = {"Weighted recent average": [], "Seasonal naive": []}
    for i in actual_indices:
        if i >= 3:
            errors["Weighted recent average"].append(abs(_weighted(values[:i]) - values[i]))
        if i >= 12:
            errors["Seasonal naive"].append(abs(_seasonal(values[:i]) - values[i]))
    return {name: {"n": len(e), "MAE kWh": round(sum(e)/len(e),1)} for name,e in errors.items() if e}

if __name__ == "__main__":
    print(benchmark())
