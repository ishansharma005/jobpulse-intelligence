
import os
import psycopg2
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_connection():

    connection = psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    return connection


if __name__ == "__main__":

    try:
        connection = get_connection()

        cursor = connection.cursor()

        cursor.execute(
            "SELECT current_database(), version();"
        )

        result = cursor.fetchone()

        print("PostgreSQL connection successful!")

        print("Database:", result[0])

        print("Version:", result[1])

        cursor.close()
        connection.close()

    except Exception as error:

        print("Database connection failed:")
        print(error)
