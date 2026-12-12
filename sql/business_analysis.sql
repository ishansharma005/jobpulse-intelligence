
-- ==========================================
-- JOBPULSE INTELLIGENCE
-- SQL BUSINESS ANALYSIS
-- ==========================================


-- 1. OVERALL JOB MARKET OVERVIEW

SELECT
    COUNT(*) AS total_jobs,
    COUNT(DISTINCT company_name) AS total_companies,
    COUNT(DISTINCT category) AS total_categories,
    COUNT(DISTINCT candidate_required_location) AS total_locations
FROM jobs;


-- 2. TOP 15 IN-DEMAND SKILLS

SELECT
    skill,
    COUNT(DISTINCT job_id) AS jobs_demanding_skill
FROM job_skills
GROUP BY skill
ORDER BY jobs_demanding_skill DESC
LIMIT 15;


-- 3. JOB DISTRIBUTION BY CATEGORY

SELECT
    category,
    COUNT(*) AS total_jobs
FROM jobs
WHERE category IS NOT NULL
GROUP BY category
ORDER BY total_jobs DESC;


-- 4. TOP 10 COMPANIES BY JOB LISTINGS

SELECT
    company_name,
    COUNT(*) AS total_jobs
FROM jobs
WHERE company_name IS NOT NULL
GROUP BY company_name
ORDER BY total_jobs DESC
LIMIT 10;


-- 5. JOB DISTRIBUTION BY LOCATION

SELECT
    candidate_required_location,
    COUNT(*) AS total_jobs
FROM jobs
WHERE candidate_required_location IS NOT NULL
GROUP BY candidate_required_location
ORDER BY total_jobs DESC
LIMIT 15;


-- 6. JOB TYPE DISTRIBUTION

SELECT
    job_type,
    COUNT(*) AS total_jobs
FROM jobs
WHERE job_type IS NOT NULL
GROUP BY job_type
ORDER BY total_jobs DESC;


-- 7. SALARY AVAILABILITY

SELECT
    COUNT(*) AS total_jobs,
    COUNT(salary) AS jobs_with_salary,
    COUNT(*) - COUNT(salary) AS jobs_without_salary,
    ROUND(
        100.0 * COUNT(salary) / NULLIF(COUNT(*), 0),
        2
    ) AS salary_disclosure_percentage
FROM jobs;


-- 8. SKILL DEMAND BY JOB CATEGORY

SELECT
    j.category,
    js.skill,
    COUNT(DISTINCT j.id) AS job_count
FROM jobs j
JOIN job_skills js
    ON j.id = js.job_id
WHERE j.category IS NOT NULL
GROUP BY j.category, js.skill
ORDER BY j.category, job_count DESC;


-- 9. PYTHON AND SQL SKILL COMBINATION

SELECT COUNT(*) AS jobs_requiring_both
FROM (
    SELECT job_id
    FROM job_skills
    WHERE skill IN ('Python', 'SQL')
    GROUP BY job_id
    HAVING COUNT(DISTINCT skill) = 2
) AS matched_jobs;


-- 10. JOBS WITH THE HIGHEST NUMBER OF DETECTED SKILLS

SELECT
    id,
    title,
    company_name,
    total_skills
FROM jobs
ORDER BY total_skills DESC NULLS LAST
LIMIT 10;


-- 11. RECENT JOB POSTINGS

SELECT
    title,
    company_name,
    category,
    publication_date
FROM jobs
WHERE publication_date IS NOT NULL
ORDER BY publication_date DESC
LIMIT 15;
