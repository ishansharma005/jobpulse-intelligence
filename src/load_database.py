
import json
import sys
import pandas as pd
from pathlib import Path

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from database import get_connection


# --------------------------------
# 1. PROJECT PATHS
# --------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "jobs_featured.csv"


# --------------------------------
# 2. LOAD FEATURE-ENGINEERED DATA
# --------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        "jobs_featured.csv not found. Run feature_engineering.py first."
    )

df = pd.read_csv(INPUT_FILE)

print("Dataset loaded:", df.shape)


# --------------------------------
# 3. HELPER FUNCTIONS
# --------------------------------

def clean_value(value):

    if pd.isna(value):
        return None

    return value


def parse_skills(value):

    if pd.isna(value):
        return []

    try:
        skills = json.loads(value)

        if isinstance(skills, list):
            return skills

    except (ValueError, TypeError):
        pass

    return []


# --------------------------------
# 4. CONNECT TO POSTGRESQL
# --------------------------------

connection = get_connection()
cursor = connection.cursor()

try:

    # --------------------------------
    # 5. CREATE JOBS TABLE
    # --------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (

            id TEXT PRIMARY KEY,
            url TEXT,
            title TEXT,
            company_name TEXT,
            company_logo_url TEXT,
            category TEXT,
            tags TEXT,
            job_type TEXT,
            publication_date TIMESTAMPTZ,
            candidate_required_location TEXT,
            salary TEXT,
            description TEXT,
            total_skills INTEGER,
            has_python BOOLEAN,
            has_sql BOOLEAN,
            has_excel BOOLEAN,
            has_power_bi BOOLEAN
        );
    """)

    print("Jobs table created or already exists.")


    # --------------------------------
    # 6. CREATE JOB SKILLS TABLE
    # --------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS job_skills (

            job_id TEXT REFERENCES jobs(id) ON DELETE CASCADE,
            skill TEXT NOT NULL,

            PRIMARY KEY (job_id, skill)
        );
    """)

    print("Job skills table created or already exists.")


    # --------------------------------
    # 7. INSERT JOB RECORDS
    # --------------------------------

    job_columns = [
        "id",
        "url",
        "title",
        "company_name",
        "company_logo_url",
        "category",
        "tags",
        "job_type",
        "publication_date",
        "candidate_required_location",
        "salary",
        "description",
        "total_skills",
        "has_python",
        "has_sql",
        "has_excel",
        "has_power_bi"
    ]

    available_columns = [
        column for column in job_columns
        if column in df.columns
    ]

    required_columns = ["id"]

    if not all(column in available_columns for column in required_columns):
        raise ValueError("The dataset must contain an id column.")

    for column in job_columns:
        if column not in df.columns:
            df[column] = None

    insert_job_query = """
        INSERT INTO jobs (
            id, url, title, company_name, company_logo_url,
            category, tags, job_type, publication_date,
            candidate_required_location, salary, description,
            total_skills, has_python, has_sql, has_excel, has_power_bi
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s, %s, %s, %s
        )
        ON CONFLICT (id) DO UPDATE SET
            url = EXCLUDED.url,
            title = EXCLUDED.title,
            company_name = EXCLUDED.company_name,
            company_logo_url = EXCLUDED.company_logo_url,
            category = EXCLUDED.category,
            tags = EXCLUDED.tags,
            job_type = EXCLUDED.job_type,
            publication_date = EXCLUDED.publication_date,
            candidate_required_location = EXCLUDED.candidate_required_location,
            salary = EXCLUDED.salary,
            description = EXCLUDED.description,
            total_skills = EXCLUDED.total_skills,
            has_python = EXCLUDED.has_python,
            has_sql = EXCLUDED.has_sql,
            has_excel = EXCLUDED.has_excel,
            has_power_bi = EXCLUDED.has_power_bi;
    """

    job_records = []

    for _, row in df.iterrows():

        job_id = clean_value(row["id"])

        if job_id is None:
            continue

        record = (
            str(job_id),
            clean_value(row["url"]),
            clean_value(row["title"]),
            clean_value(row["company_name"]),
            clean_value(row["company_logo_url"]),
            clean_value(row["category"]),
            clean_value(row["tags"]),
            clean_value(row["job_type"]),
            clean_value(row["publication_date"]),
            clean_value(row["candidate_required_location"]),
            clean_value(row["salary"]),
            clean_value(row["description"]),
            clean_value(row["total_skills"]),
            clean_value(row["has_python"]),
            clean_value(row["has_sql"]),
            clean_value(row["has_excel"]),
            clean_value(row["has_power_bi"])
        )

        job_records.append(record)

    cursor.executemany(insert_job_query, job_records)

    print("Job records loaded:", len(job_records))


    # --------------------------------
    # 8. INSERT INDIVIDUAL JOB SKILLS
    # --------------------------------

    insert_skill_query = """
        INSERT INTO job_skills (job_id, skill)
        VALUES (%s, %s)
        ON CONFLICT (job_id, skill) DO NOTHING;
    """

    skill_records = []

    for _, row in df.iterrows():

        job_id = clean_value(row["id"])

        if job_id is None:
            continue

        skills = parse_skills(row.get("extracted_skills"))

        for skill in skills:

            skill_records.append(
                (str(job_id), skill)
            )

    cursor.executemany(insert_skill_query, skill_records)

    print("Job-skill records loaded:", len(skill_records))


    # --------------------------------
    # 9. COMMIT TRANSACTION
    # --------------------------------

    connection.commit()

    print("\nData successfully loaded into PostgreSQL!")


except Exception as error:

    connection.rollback()

    print("\nDatabase loading failed:")
    print(error)

    raise

finally:

    cursor.close()
    connection.close()


# --------------------------------
# 10. FINAL SUMMARY
# --------------------------------

print("\n========== DATABASE LOADING COMPLETE ==========")
