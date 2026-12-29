from pathlib import Path
import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "SBAnational.csv"

FEATURES = [
    "State", "BankState", "NAICS", "ApprovalFY",
    "Term", "NoEmp", "NewExist", "CreateJob",
    "RetainedJob", "FranchiseCode", "UrbanRural",
    "RevLineCr", "LowDoc", "DisbursementGross",
    "GrAppv", "SBA_Appv"
]

CATEGORICAL_FEATURES = [
    "State", "BankState", "RevLineCr", "LowDoc",
    "NAICS", "NewExist", "FranchiseCode", "UrbanRural"
]

NUMERICAL_FEATURES = [
    "Term", "NoEmp", "GrAppv", "SBA_Appv"
]

def load_data():
    df = pd.read_csv(DATA_PATH, low_memory=False)

    df = df[df["MIS_Status"].isin(["P I F", "CHGOFF"])].copy()

    df["target"] = df["MIS_Status"].map({
        "P I F": 1,
        "CHGOFF": 0
    })

    df["year"] = pd.to_numeric(
        df["ApprovalFY"].astype(str)
        .str.extract(r"^(\d{4})")[0],
        errors="coerce"
    )

    df = df.dropna(subset=["year"])

    for column in ["DisbursementGross", "GrAppv", "SBA_Appv"]:
        df[column] = pd.to_numeric(
            df[column].astype(str)
            .str.replace(r"[$, ]", "", regex=True),
            errors="coerce"
        )

    for column in ["RevLineCr", "LowDoc"]:
        df[column] = df[column].where(
            df[column].isin(["Y", "N"])
        )

    return df


if __name__ == "__main__":
    df = load_data()

    print("Cleaned dataset:", df.shape)
    print("\nTarget distribution:")
    print(df["target"].value_counts())

    print("\nTemporal split sizes:")
    print("Training:", (df["year"] <= 2004).sum())
    print("Validation:", df["year"].between(2005, 2006).sum())
    print("Testing:", df["year"].between(2007, 2009).sum())