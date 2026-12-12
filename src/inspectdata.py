import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

files = list(PROCESSED_DIR.glob("jobs_collected_*.csv"))

if not files:
    raise FileNotFoundError("No collected CSV file found.")

latest_file = max(files, key=lambda file: file.stat().st_mtime)

df = pd.read_csv(latest_file)

print("\nFILE:", latest_file.name)

print("\nDATASET SHAPE:")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\nACTUAL COLUMN NAMES:")
for column in df.columns:
    print("-", column)

print("\nDATA TYPES:")
print(df.dtypes)

print("\nMISSING VALUES:")
print(df.isnull().sum())

print("\nFIRST 5 JOB TITLES:")
if "title" in df.columns:
    print(df["title"].head().to_string(index=False))

print("\nFIRST 5 COMPANIES:")
if "company_name" in df.columns:
    print(df["company_name"].head().to_string(index=False))