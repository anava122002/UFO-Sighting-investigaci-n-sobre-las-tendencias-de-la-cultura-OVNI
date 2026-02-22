from pathlib import Path
from src.io import load_csv, save_csv
from src.cleaning import clean
from src.features import build_features
import src.viz


def main():
    root = Path(__file__).resolve().parent
    raw_path = root / "data" / "complete_raw.csv"
    out_path = root / "data" /"complete_clean.csv"

    df = load_csv(raw_path)
    df = clean(df)
    df = build_features(df)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    save_csv(df, out_path)
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    main()