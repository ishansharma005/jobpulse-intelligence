
import os
import json
from dotenv import load_dotenv
from google import genai

from market_insights import get_market_insights

# Load environment variables
load_dotenv()

# Initialize Gemini
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


def generate_market_analysis():

    # Fetch actual PostgreSQL data
    market_data = get_market_insights()

    # Convert Python dictionary into JSON
    market_data_json = json.dumps(
        market_data,
        indent=2,
        default=str
    )

    prompt = f"""
    You are JobPulse Intelligence, an AI-powered job market analyst.

    Analyse the following real job-market data retrieved from PostgreSQL.

    DATA:
    {market_data_json}

    Instructions:
    1. Explain the overall job-market situation.
    2. Identify the most demanded skills.
    3. Explain the major hiring categories and locations.
    4. Analyse salary disclosure patterns.
    5. Highlight interesting hiring trends.
    6. Give practical recommendations to job seekers.

    Important rules:
    - Use only the supplied data for factual claims.
    - Never invent statistics or numbers.
    - If information is unavailable, clearly mention it.
    - The dataset comes from Remotive remote job listings.
    - Do not claim that it represents the entire global job market.
    - Skill extraction is keyword-based, not advanced NLP.
    - Distinguish observations from recommendations.
    - Write in clear, professional business language.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


if __name__ == "__main__":

    print("\nGenerating AI Job Market Analysis...\n")

    analysis = generate_market_analysis()

    print("=" * 60)
    print("JOBPULSE INTELLIGENCE — AI MARKET ANALYSIS")
    print("=" * 60)

    print(analysis)
