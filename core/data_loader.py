from pathlib import Path
import pandas as pd


class DataLoader:

    def __init__(self):
        base_dir = Path(__file__).resolve().parent.parent
        self.file_path = base_dir / "data" / "queries.csv"

    def load_data(self):
        return pd.read_csv(self.file_path)


if __name__ == "__main__":

    loader = DataLoader()

    data = loader.load_data()

    print("\nDataset loaded successfully!\n")
    print(data)

    print("\nNumber of queries:", len(data))
    print("\nColumns:")
    print(list(data.columns))