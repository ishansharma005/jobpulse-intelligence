import requests
import pandas as pd
import json
from pathlib import Path
from datetime import datetime, timezone


from pathlib import Path

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Data directories
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# Create directories if they don't exist
RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
# ---------------------------------
# 2. API configuration
# ---------------------------------

API_URL = "https://remotive.com/api/remote-jobs"

params = {
    "limit": 100
}

headers = {
    "User-Agent": "JobPulseIntelligence/1.0 (personal analytics project)"
}


# ---------------------------------
# 3. Fetch data from API
# ---------------------------------

def collect_jobs():

    print("Connecting to Remotive API...")

    try:
        response = requests.get(
            API_URL,
            params=params,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        jobs = data.get("jobs", [])

        if not jobs:
            raise ValueError("No job listings found in API response.")

        print(f"Successfully collected {len(jobs)} jobs.")

        # ---------------------------------
        # 4. Save original API response
        # ---------------------------------

        timestamp = datetime.now(timezone.utc).strftime(
            "%Y%m%d_%H%M%S"
        )

        raw_file = RAW_DIR / f"jobs_raw_{timestamp}.json"

        with open(raw_file, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        print(f"Raw data saved: {raw_file}")

        # ---------------------------------
        # 5. Convert jobs into DataFrame
        # ---------------------------------

        df = pd.json_normalize(jobs)

        # ---------------------------------
        # 6. Save structured CSV
        # ---------------------------------

        csv_file = PROCESSED_DIR / f"jobs_collected_{timestamp}.csv"

        df.to_csv(csv_file, index=False, encoding="utf-8-sig")

        print(f"CSV dataset saved: {csv_file}")

        # ---------------------------------
        # 7. Display data information
        # ---------------------------------

        print("\nDataset Preview:")
        print(df.head())

        print("\nDataset Shape:")
        print(df.shape)

        print("\nColumn Names:")
        print(df.columns.tolist())

        print("\nMissing Values:")
        print(df.isnull().sum())

        return df

    except requests.exceptions.RequestException as error:
        print(f"API connection error: {error}")

    except (ValueError, json.JSONDecodeError) as error:
        print(f"Data processing error: {error}")

    return None


# ---------------------------------
# 8. Run the collection pipeline
# ---------------------------------

if __name__ == "__main__":

    jobs_df = collect_jobs()

    if jobs_df is not None:
        print("\nData collection completed successfully!")
