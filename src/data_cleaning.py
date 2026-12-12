
import pandas as pd
import ast
import re
from pathlib import Path
from bs4 import BeautifulSoup


# --------------------------------
# 1. PROJECT PATHS
# --------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------
# 2. LOAD LATEST COLLECTED DATA
# --------------------------------

files = list(PROCESSED_DIR.glob("jobs_collected_*.csv"))

if not files:
    raise FileNotFoundError(
        "No collected dataset found. Run data_collection.py first."
    )

latest_file = max(
    files,
    key=lambda file: file.stat().st_mtime
)

print(f"\nLoading dataset: {latest_file.name}")

df = pd.read_csv(latest_file)

initial_rows = len(df)

print("\nOriginal dataset shape:", df.shape)


# --------------------------------
# 3. STANDARDIZE COLUMN NAMES
# --------------------------------

df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(r"\s+", "_", regex=True)
    .str.replace(r"[^a-z0-9_]", "", regex=True)
)

print("\nColumn names standardized.")


# --------------------------------
# 4. REMOVE DUPLICATE JOBS
# --------------------------------

if "id" in df.columns:

    before = len(df)

    df = df.drop_duplicates(
        subset=["id"],
        keep="first"
    )

    print("Duplicate jobs removed:", before - len(df))

elif "url" in df.columns:

    before = len(df)

    df = df.drop_duplicates(
        subset=["url"],
        keep="first"
    )

    print("Duplicate jobs removed:", before - len(df))


# --------------------------------
# 5. CLEAN TEXT COLUMNS
# --------------------------------

text_columns = [
    "title",
    "company_name",
    "category",
    "job_type",
    "candidate_required_location",
    "salary",
    "url",
    "company_logo_url"
]

for column in text_columns:

    if column in df.columns:

        df[column] = df[column].apply(
            lambda value: value.strip()
            if isinstance(value, str)
            else value
        )


# --------------------------------
# 6. HANDLE MISSING COMPANY LOGOS
# --------------------------------

if "company_logo_url" in df.columns:

    logo_missing = df["company_logo_url"].isna().sum()

    print("\nMissing company logos:", logo_missing)

    # Preserve missing logo values as NULL.
    # The dashboard will display a placeholder image.


# --------------------------------
# 7. CLEAN HTML JOB DESCRIPTIONS
# --------------------------------

def clean_html(value):

    if pd.isna(value):
        return ""

    soup = BeautifulSoup(
        str(value),
        "html.parser"
    )

    text = soup.get_text(
        separator=" ",
        strip=True
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


if "description" in df.columns:

    df["description"] = df["description"].apply(
        clean_html
    )

    print("HTML descriptions converted into plain text.")


# --------------------------------
# 8. STANDARDIZE JOB TAGS
# --------------------------------

def clean_tags(value):

    if pd.isna(value):
        return []

    if isinstance(value, list):
        tags = value

    elif isinstance(value, str):

        try:
            parsed = ast.literal_eval(value)

            if isinstance(parsed, list):
                tags = parsed
            else:
                tags = [value]

        except (ValueError, SyntaxError):
            tags = [value]

    else:
        return []

    cleaned = []

    for tag in tags:

        tag = str(tag).strip()

        if tag:
            cleaned.append(tag)

    return list(dict.fromkeys(cleaned))


if "tags" in df.columns:

    df["tags"] = df["tags"].apply(
        clean_tags
    )

    df["tags_count"] = df["tags"].apply(len)

    df["tags"] = df["tags"].apply(
        lambda tags: " | ".join(tags)
    )

    print("Job tags standardized.")


# --------------------------------
# 9. CONVERT PUBLICATION DATE
# --------------------------------

if "publication_date" in df.columns:

    df["publication_date"] = pd.to_datetime(
        df["publication_date"],
        errors="coerce",
        utc=True
    )

    print("Publication dates converted.")


# --------------------------------
# 10. GENERATE MISSING VALUE REPORT
# --------------------------------

missing_values = df.isnull().sum()

missing_percentage = (
    df.isnull().mean() * 100
).round(2)

quality_report = pd.DataFrame({
    "missing_values": missing_values,
    "missing_percentage": missing_percentage
})

print("\nMissing Value Report:")
print(quality_report.to_string())


# --------------------------------
# 11. SAVE CLEANED DATASET
# --------------------------------

output_file = PROCESSED_DIR / "jobs_cleaned.csv"

df.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

print("\nCleaned dataset saved:", output_file)


# --------------------------------
# 12. SAVE DATA QUALITY REPORT
# --------------------------------

report_file = PROCESSED_DIR / "data_quality_report.csv"

quality_report.to_csv(
    report_file,
    encoding="utf-8-sig"
)

print("Data quality report saved:", report_file)


# --------------------------------
# 13. FINAL CLEANING SUMMARY
# --------------------------------

print("\n========== CLEANING SUMMARY ==========")

print("Original rows:", initial_rows)

print("Final rows:", len(df))

print("Rows removed:", initial_rows - len(df))

print("Final columns:", df.columns.tolist())

print("Final dataset shape:", df.shape)

print("\nDATA CLEANING COMPLETED SUCCESSFULLY!")
