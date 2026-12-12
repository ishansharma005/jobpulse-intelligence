
import pandas as pd
import re
import json
from pathlib import Path
from collections import Counter


# --------------------------------
# 1. PROJECT PATHS
# --------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

INPUT_FILE = PROCESSED_DIR / "jobs_cleaned.csv"

OUTPUT_FILE = PROCESSED_DIR / "jobs_featured.csv"

SKILL_SUMMARY_FILE = PROCESSED_DIR / "skill_demand.csv"


# --------------------------------
# 2. LOAD CLEANED DATA
# --------------------------------

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        "jobs_cleaned.csv not found. Complete data cleaning first."
    )

df = pd.read_csv(INPUT_FILE)

print("Cleaned dataset loaded:", df.shape)


# --------------------------------
# 3. DEFINE SKILL TAXONOMY
# --------------------------------

SKILL_TAXONOMY = {

    "Python": ["python"],

    "SQL": ["sql", "structured query language"],

    "Excel": ["excel", "microsoft excel"],

    "Power BI": ["power bi", "powerbi"],

    "Tableau": ["tableau"],

    "R": ["r programming", "r language"],

    "Java": ["java"],

    "JavaScript": ["javascript"],

    "React": ["react", "react.js"],

    "Node.js": ["node.js", "nodejs"],

    "Machine Learning": [
        "machine learning",
        "ml models"
    ],

    "Deep Learning": ["deep learning"],

    "Artificial Intelligence": [
        "artificial intelligence",
        "ai"
    ],

    "NLP": [
        "natural language processing",
        "nlp"
    ],

    "Generative AI": [
        "generative ai",
        "gen ai",
        "genai"
    ],

    "AWS": [
        "amazon web services",
        "aws"
    ],

    "Azure": ["azure", "microsoft azure"],

    "Google Cloud": [
        "google cloud",
        "gcp"
    ],

    "Docker": ["docker"],

    "Kubernetes": ["kubernetes"],

    "Git": ["git", "github"],

    "Statistics": ["statistics", "statistical analysis"],

    "Data Analysis": [
        "data analysis",
        "data analytics"
    ],

    "Data Visualization": [
        "data visualization",
        "data visualisation"
    ],

    "Pandas": ["pandas"],

    "NumPy": ["numpy"],

    "Matplotlib": ["matplotlib"],

    "ETL": [
        "etl",
        "extract transform load"
    ],

    "PostgreSQL": [
        "postgresql",
        "postgres"
    ],

    "MySQL": ["mysql"],

    "MongoDB": ["mongodb"],

    "Big Data": ["big data"],

    "Spark": ["apache spark", "pyspark"],

    "Communication": [
        "communication skills",
        "verbal communication"
    ],

    "Project Management": [
        "project management",
        "project manager"
    ],

    "Agile": ["agile", "scrum"],

}


# --------------------------------
# 4. EXTRACT SKILLS
# --------------------------------

def extract_skills(description, tags):

    description = str(description).lower()

    tags = str(tags).lower()

    text = description + " " + tags

    extracted = []

    for skill, keywords in SKILL_TAXONOMY.items():

        for keyword in keywords:

            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(keyword.lower())
                + r"(?![a-z0-9])"
            )

            if re.search(pattern, text):

                extracted.append(skill)

                break

    return extracted


# --------------------------------
# 5. APPLY SKILL EXTRACTION
# --------------------------------

df["extracted_skills"] = df.apply(

    lambda row: extract_skills(
        row.get("description", ""),
        row.get("tags", "")
    ),

    axis=1
)


# --------------------------------
# 6. CREATE ADDITIONAL FEATURES
# --------------------------------

df["total_skills"] = df["extracted_skills"].apply(len)

df["has_python"] = df["extracted_skills"].apply(
    lambda skills: "Python" in skills
)

df["has_sql"] = df["extracted_skills"].apply(
    lambda skills: "SQL" in skills
)

df["has_excel"] = df["extracted_skills"].apply(
    lambda skills: "Excel" in skills
)

df["has_power_bi"] = df["extracted_skills"].apply(
    lambda skills: "Power BI" in skills
)


# --------------------------------
# 7. CALCULATE SKILL DEMAND
# --------------------------------

skill_counter = Counter()

for skills in df["extracted_skills"]:

    skill_counter.update(skills)


skill_summary = pd.DataFrame(

    skill_counter.items(),

    columns=["skill", "job_count"]

)

if not skill_summary.empty:

    skill_summary["demand_percentage"] = (
        skill_summary["job_count"] / len(df) * 100
    ).round(2)

    skill_summary = skill_summary.sort_values(
        by="job_count",
        ascending=False
    )


# --------------------------------
# 8. SAVE FEATURE-ENGINEERED DATA
# --------------------------------

df["extracted_skills"] = df["extracted_skills"].apply(
    json.dumps
)

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

skill_summary.to_csv(
    SKILL_SUMMARY_FILE,
    index=False,
    encoding="utf-8-sig"
)


# --------------------------------
# 9. DISPLAY RESULTS
# --------------------------------

print("\n========== FEATURE ENGINEERING SUMMARY ==========")

print("Total jobs processed:", len(df))

print("Total unique skills identified:", len(skill_counter))

print("\nTop 15 demanded skills:")

print(skill_summary.head(15).to_string(index=False))

print("\nFeature-engineered dataset saved:", OUTPUT_FILE)

print("Skill demand report saved:", SKILL_SUMMARY_FILE)

print("\nFEATURE ENGINEERING COMPLETED SUCCESSFULLY!")
