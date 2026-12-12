

import streamlit as st
import pandas as pd
import plotly.express as px
import sys
from pathlib import Path

from database import get_connection

# Add src directory to Python path
PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"
sys.path.append(str(SRC_DIR))

from ai_analyst import generate_market_analysis
from ai_chatbot import answer_job_question

# Page configuration must come before other Streamlit commands
st.set_page_config(
    page_title="JobPulse Intelligence",
    page_icon="📊",
    layout="wide"
)


# -----------------------------------
# DASHBOARD FILTERS
# -----------------------------------

st.sidebar.title("Dashboard Filters")

connection = get_connection()

try:
    categories = pd.read_sql_query(
        "SELECT DISTINCT category FROM jobs WHERE category IS NOT NULL ORDER BY category",
        connection
    )["category"].tolist()

    job_types = pd.read_sql_query(
        "SELECT DISTINCT job_type FROM jobs WHERE job_type IS NOT NULL ORDER BY job_type",
        connection
    )["job_type"].tolist()

    locations = pd.read_sql_query(
        """SELECT DISTINCT candidate_required_location
           FROM jobs
           WHERE candidate_required_location IS NOT NULL
           ORDER BY candidate_required_location""",
        connection
    )["candidate_required_location"].tolist()

finally:
    connection.close()

selected_category = st.sidebar.multiselect(
    "Select Job Category",
    categories
)

selected_job_type = st.sidebar.multiselect(
    "Select Job Type",
    job_types
)

selected_location = st.sidebar.multiselect(
    "Select Hiring Location",
    locations
)


# -----------------------------------
# FILTERED DATA FUNCTION
# -----------------------------------

def load_filtered_data(query):
    conditions = []
    params = []

    if selected_category:
        conditions.append("j.category = ANY(%s)")
        params.append(selected_category)

    if selected_job_type:
        conditions.append("j.job_type = ANY(%s)")
        params.append(selected_job_type)

    if selected_location:
        conditions.append(
            "j.candidate_required_location = ANY(%s)"
        )
        params.append(selected_location)

    # Insert filters before GROUP BY, ORDER BY or LIMIT
    if conditions:
        filter_condition = " AND " + " AND ".join(conditions)

        query_parts = query.split("GROUP BY", 1)

        if len(query_parts) == 2:
            query = (
                query_parts[0]
                + filter_condition
                + "\nGROUP BY"
                + query_parts[1]
            )
        else:
            query += filter_condition

    connection = get_connection()

    try:
        return pd.read_sql_query(
            query,
            connection,
            params=params
        )
    finally:
        connection.close()




# -----------------------------------
# DATABASE QUERY FUNCTION
# -----------------------------------


def get_dashboard_metrics():

    query = """
    SELECT
        COUNT(DISTINCT j.id) AS total_jobs,
        COUNT(DISTINCT j.company_name) AS total_companies,

        COUNT(DISTINCT CASE
            WHEN j.salary IS NOT NULL AND BTRIM(j.salary) <> ''
            THEN j.id
        END) AS salary_disclosed,

        COUNT(DISTINCT js.skill) AS unique_skills

    FROM jobs j

    LEFT JOIN job_skills js
        ON j.id = js.job_id

    WHERE 1=1
    """

    metrics_df = load_filtered_data(query)

    return metrics_df.iloc[0].to_dict()



# -----------------------------------
# DASHBOARD HEADER
# -----------------------------------

st.title("📊 JobPulse Intelligence")
st.subheader("Job Market Intelligence & Skill Gap Analysis")

st.caption(
    "Explore remote job demand, hiring companies, salary transparency "
    "and in-demand skills using Remotive job data."
)

st.divider()

# -----------------------------------
# KPI METRICS
# -----------------------------------

st.header("Market Overview")

try:
    metrics = get_dashboard_metrics()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        label="Total Jobs",
        value=f"{metrics['total_jobs']:,}"
    )

    col2.metric(
        label="Hiring Companies",
        value=f"{metrics['total_companies']:,}"
    )

    col3.metric(
        label="Unique Skills",
        value=f"{metrics['unique_skills']:,}"
    )

    col4.metric(
        label="Jobs With Salary Information",
        value=f"{metrics['salary_disclosed']:,}"
    )

except Exception as error:
    st.error("Unable to load dashboard data from PostgreSQL.")
    st.exception(error)

st.divider()

st.caption(
    "Data source: Remotive API. Skill detection is keyword-based, "
    "so extracted skills should be treated as indicative rather than definitive."
)




# -----------------------------------
# CHARTS SECTION
# -----------------------------------

st.markdown("---")
st.header("Job Market Insights")


# Function to fetch chart data from PostgreSQL
def load_chart_data(query):
    connection = get_connection()
    try:
        dataframe = pd.read_sql_query(query, connection)
        return dataframe
    finally:
        connection.close()



# 1. Top 10 demanded skills

st.subheader("Top 10 Most Demanded Skills")

skills_query = """
SELECT js.skill, COUNT(DISTINCT js.job_id) AS job_count
FROM job_skills js
JOIN jobs j ON j.id = js.job_id
WHERE 1=1
"""

skills_df = load_filtered_data(skills_query + """
GROUP BY js.skill
ORDER BY job_count DESC
LIMIT 10
""")

fig_skills = px.bar(
    skills_df,
    x="job_count",
    y="skill",
    orientation="h",
    title="Top 10 Skills in Remote Job Listings",
    labels={"job_count": "Number of Jobs", "skill": "Skill"}
)

fig_skills.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig_skills, use_container_width=True)



# 2. Jobs by category

st.subheader("Jobs by Category")

category_query = """
SELECT j.category, COUNT(*) AS job_count
FROM jobs j
WHERE j.category IS NOT NULL
"""

category_df = load_filtered_data(category_query + """
GROUP BY j.category
ORDER BY job_count DESC
LIMIT 10
""")

fig_category = px.bar(
    category_df,
    x="category",
    y="job_count",
    title="Job Listings by Category",
    labels={"category": "Job Category", "job_count": "Number of Jobs"}
)

st.plotly_chart(fig_category, use_container_width=True)





# 3. Job type distribution

st.subheader("Job Type Distribution")

job_type_query = """
SELECT j.job_type, COUNT(*) AS job_count
FROM jobs j
WHERE j.job_type IS NOT NULL
"""

job_type_df = load_filtered_data(job_type_query + """
GROUP BY j.job_type
ORDER BY job_count DESC
""")

fig_job_type = px.pie(
    job_type_df,
    names="job_type",
    values="job_count",
    title="Distribution of Job Types",
    hole=0.4
)

st.plotly_chart(fig_job_type, use_container_width=True)





# 4. Top 10 hiring locations

st.subheader("Top 10 Hiring Locations")

location_query = """
SELECT j.candidate_required_location AS location,
       COUNT(*) AS job_count
FROM jobs j
WHERE j.candidate_required_location IS NOT NULL
"""

location_df = load_filtered_data(location_query + """
GROUP BY j.candidate_required_location
ORDER BY job_count DESC
LIMIT 10
""")

fig_location = px.bar(
    location_df,
    x="job_count",
    y="location",
    orientation="h",
    title="Top Hiring Locations",
    labels={"job_count": "Number of Jobs", "location": "Location"}
)

fig_location.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig_location, use_container_width=True)




# 5. Salary disclosure overview

st.subheader("Salary Disclosure")

salary_query = """
SELECT
    CASE
        WHEN j.salary IS NOT NULL AND BTRIM(j.salary) <> ''
        THEN 'Salary Disclosed'
        ELSE 'Salary Not Disclosed'
    END AS salary_status,
    COUNT(*) AS job_count
FROM jobs j
WHERE 1=1
"""

salary_df = load_filtered_data(salary_query + """
GROUP BY salary_status
""")

fig_salary = px.pie(
    salary_df,
    names="salary_status",
    values="job_count",
    title="Salary Information Availability",
    hole=0.4
)

st.plotly_chart(fig_salary, use_container_width=True)



# -----------------------------------
# JOB EXPLORER
# -----------------------------------

st.divider()

st.header("Explore Job Listings")

st.write(
    "Search and explore individual remote job opportunities "
    "from the collected job database."
)

search_term = st.text_input(
    "Search by Job Title or Company",
    placeholder="Example: Data Analyst, Python, Google..."
)

job_query = """
SELECT
    j.id,
    j.title,
    j.company_name,
    j.category,
    j.job_type,
    j.candidate_required_location,
    j.salary,
    j.publication_date,
    j.url
FROM jobs j
WHERE 1=1
"""

job_conditions = []
job_params = []

# Apply sidebar filters
if selected_category:
    job_conditions.append("j.category = ANY(%s)")
    job_params.append(selected_category)

if selected_job_type:
    job_conditions.append("j.job_type = ANY(%s)")
    job_params.append(selected_job_type)

if selected_location:
    job_conditions.append(
        "j.candidate_required_location = ANY(%s)"
    )
    job_params.append(selected_location)

# Apply search
if search_term:
    job_conditions.append(
        "(j.title ILIKE %s OR j.company_name ILIKE %s)"
    )
    search_pattern = f"%{search_term}%"
    job_params.extend([search_pattern, search_pattern])

if job_conditions:
    job_query += " AND " + " AND ".join(job_conditions)

job_query += " ORDER BY j.publication_date DESC LIMIT 100"

connection = get_connection()

try:
    jobs_df = pd.read_sql_query(
        job_query,
        connection,
        params=job_params
    )
finally:
    connection.close()

st.caption(f"Showing {len(jobs_df)} job listings (maximum 100).")

if not jobs_df.empty:

    for _, job in jobs_df.iterrows():

        with st.container(border=True):

            st.subheader(job["title"])

            st.write(f"**Company:** {job['company_name'] or 'Not available'}")

            col1, col2 = st.columns(2)

            with col1:
                st.write(f"**Category:** {job['category'] or 'Not available'}")
                st.write(f"**Job Type:** {job['job_type'] or 'Not available'}")

            with col2:
                st.write(
                    f"**Location:** "
                    f"{job['candidate_required_location'] or 'Not available'}"
                )
                st.write(f"**Salary:** {job['salary'] or 'Not disclosed'}")

            if pd.notna(job["publication_date"]):
                st.write(
                    f"**Published:** "
                    f"{job['publication_date'].strftime('%d %b %Y')}"
                )

            if pd.notna(job["url"]) and job["url"]:
                st.link_button(
                    "View Original Job",
                    job["url"]
                )

else:
    st.info("No jobs found matching your search and filters.")



# -----------------------------------
# AI MARKET ANALYST
# -----------------------------------

st.divider()

st.header("🤖 AI Market Analyst")

st.write(
    "Generate an AI-powered analysis of the remote job market "
    "using real data stored in PostgreSQL."
)

if st.button("Generate Market Analysis", type="primary"):

    with st.spinner("Gemini is analysing the job market..."):

        try:
            analysis = generate_market_analysis()

            st.success("Market analysis generated successfully!")

            st.markdown(analysis)

        except Exception as error:
            st.error("Unable to generate market analysis.")
            st.exception(error)



# -----------------------------------
# JOBPULSE AI CHATBOT
# -----------------------------------

st.divider()

st.header("💬 JobPulse AI Chatbot")

st.write(
    "Ask questions about remote job demand, skills, "
    "companies, hiring categories and career opportunities."
)

# Initialize conversation history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Display previous messages
for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept new question
user_question = st.chat_input(
    "Ask something about the job market..."
)

if user_question:

    # Display user message
    with st.chat_message("user"):
        st.markdown(user_question)

    # Save user message
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_question
    })

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("JobPulse AI is thinking..."):

            try:
                answer = answer_job_question(
                    user_question,
                    st.session_state.chat_history[:-1]
                )

                st.markdown(answer)

                # Save assistant response
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as error:

                st.error("Unable to generate an answer.")
                st.exception(error)

# Clear conversation
if st.session_state.chat_history:

    if st.button("Clear Chat History"):

        st.session_state.chat_history = []
        st.rerun()
