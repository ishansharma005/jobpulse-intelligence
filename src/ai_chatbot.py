
import os
import json
from dotenv import load_dotenv
from google import genai

from market_insights import get_market_insights

# Load environment variables
load_dotenv()

# Initialize Gemini client
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


def answer_job_question(question, conversation_history=None):

    if not question or not question.strip():
        return "Please enter a question."

    # Fetch real job-market data from PostgreSQL
    market_data = get_market_insights()

    market_data_json = json.dumps(
        market_data,
        indent=2,
        default=str
    )

    # Prepare previous conversation
    history_text = ""

    if conversation_history:
        for message in conversation_history:
            role = message.get("role", "user")
            content = message.get("content", "")

            history_text += f"\n{role.upper()}: {content}\n"

    # Create the chatbot prompt
    prompt = f"""
    You are Ishu, an intelligent job market assistant.

    You help users understand remote job-market trends
    using the actual data provided below.

    DATABASE INFORMATION:
    {market_data_json}

    PREVIOUS CONVERSATION:
    {history_text}

    CURRENT USER QUESTION:
    {question}

    INSTRUCTIONS:

    1. Answer the user's question clearly and professionally.
    2. Use the supplied database information for factual claims.
    3. Never invent job counts, company names, salaries or statistics.
    4. If the database does not contain the requested information,
       explain that clearly.
    5. Provide practical career recommendations when relevant.
    6. Keep answers easy to understand.
    7. The dataset represents collected Remotive remote job listings,
       not the entire global job market.
    8. Skill detection is keyword-based, not advanced NLP.
    9. Remember the previous conversation when answering follow-up
       questions.
    10. Clearly distinguish actual data from your recommendations.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


if __name__ == "__main__":

    print("\n========== JOBPULSE AI CHATBOT ==========")
    print("Ask questions about the remote job market.")
    print("Type 'exit' to stop.\n")

    history = []

    while True:

        question = input("You: ").strip()

        if question.lower() == "exit":
            print("Chatbot: Goodbye!")
            break

        if not question:
            continue

        try:
            answer = answer_job_question(question, history)

            print("\nJobPulse AI:", answer, "\n")

            history.append({
                "role": "user",
                "content": question
            })

            history.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as error:
            print("Error:", error)
