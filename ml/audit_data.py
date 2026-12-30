from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "SBAnational.csv"

df = pd.read_csv(DATA_PATH, low_memory=False)

print("Dataset dimensions:")
print(df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nTarget distribution:")
print(df["MIS_Status"].value_counts(dropna=False))

print("\nMissing values:")
print(df.isnull().sum().sort_values(ascending=False))

print("\nLoan approval years:")
print(df["ApprovalFY"].value_counts().sort_index())