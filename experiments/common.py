from pathlib import Path
import pandas as pd
from src.models.black_scholes import BlackScholesParams

ROOT = Path(__file__).resolve().parents[1] / "results"
P = BlackScholesParams()


def save(name, rows):
    data = pd.DataFrame(rows)
    path = ROOT / "data"
    path.mkdir(parents=True, exist_ok=True)
    data.to_csv(path / (name + ".csv"), index=False)
    print(name, len(data), "rows", flush=True)
    return data
