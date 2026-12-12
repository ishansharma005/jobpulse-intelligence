
import pandas as pd
import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from database import get_connection


def get_market_insights():

    connection = get_connection()

    try:
        insights = {}

        # 1. Total jobs and companies
        query = """
        SELECT
            COUNT(DISTINCT id) AS total_jobs,
            COUNT(DISTINCT company_name) AS total_companies
        FROM jobs;
        """

        df = pd.read_sql_query(query, connection)
        insights["overview"] = df.iloc[0].to_dict()

        # 2. Top 10 demanded skills
        query = """
        SELECT
            skill,
            COUNT(DISTINCT job_id) AS job_count
        FROM job_skills
        GROUP BY skill
        ORDER BY job_count DESC
        LIMIT 10;
        """

        df = pd.read_sql_query(query, connection)
        insights["top_skills"] = df.to_dict(orient="records")

        # 3. Top 10 hiring categories
        query = """
        SELECT
            category,
            COUNT(*) AS job_count
        FROM jobs
        WHERE category IS NOT NULL
        GROUP BY category
        ORDER BY job_count DESC
        LIMIT 10;
        """

        df = pd.read_sql_query(query, connection)
        insights["top_categories"] = df.to_dict(orient="records")

        # 4. Top 10 hiring locations
        query = """
        SELECT
            candidate_required_location AS location,
            COUNT(*) AS job_count
        FROM jobs
        WHERE candidate_required_location IS NOT NULL
        GROUP BY candidate_required_location
        ORDER BY job_count DESC
        LIMIT 10;
        """

        df = pd.read_sql_query(query, connection)
        insights["top_locations"] = df.to_dict(orient="records")

        # 5. Salary disclosure statistics
        query = """
        SELECT
            COUNT(*) AS total_jobs,
            COUNT(*) FILTER (
                WHERE salary IS NOT NULL AND BTRIM(salary) <> ''
            ) AS salary_disclosed
        FROM jobs;
        """

        df = pd.read_sql_query(query, connection)
        insights["salary_statistics"] = df.iloc[0].to_dict()

        # 6. Most recent job listings
        query = """
        SELECT
            title,
            company_name,
            category,
            job_type,
            publication_date,
            salary
        FROM jobs
        ORDER BY publication_date DESC NULLS LAST
        LIMIT 10;
        """

        df = pd.read_sql_query(query, connection)
        insights["recent_jobs"] = df.to_dict(orient="records")

        return insights

    finally:
        connection.close()


if __name__ == "__main__":

    market_data = get_market_insights()

    print("\n========== JOBPULSE MARKET INSIGHTS ==========\n")

    for section, data in market_data.items():

        print(f"\n--- {section.upper()} ---")

        if isinstance(data, list):
            for item in data:
                print(item)
        else:
            print(data)
