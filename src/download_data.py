from pathlib import Path

import pandas as pd
from ucimlrepo import fetch_ucirepo


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"


DATASETS = {
    "online_retail": 352,
    "online_shoppers": 468,
}


def dataset_to_frame(dataset) -> pd.DataFrame:
    """Return one DataFrame from a ucimlrepo dataset object."""
    original = getattr(dataset.data, "original", None)
    if original is not None:
        return original.copy()

    features = dataset.data.features.copy()
    targets = dataset.data.targets
    if targets is not None:
        return pd.concat([features, targets], axis=1)
    return features


def save_dataset(name: str, dataset_id: int) -> None:
    dataset = fetch_ucirepo(id=dataset_id)
    frame = dataset_to_frame(dataset)
    output_path = RAW_DIR / f"{name}.csv"
    frame.to_csv(output_path, index=False)
    print(f"saved {name}: {frame.shape[0]} rows, {frame.shape[1]} columns -> {output_path}")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    for name, dataset_id in DATASETS.items():
        save_dataset(name, dataset_id)


if __name__ == "__main__":
    main()
