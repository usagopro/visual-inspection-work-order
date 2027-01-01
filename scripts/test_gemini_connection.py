
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


def test_connection():
    if not API_KEY:
        raise ValueError("GEMINI_API_KEY not found.")

    # Limit SDK retries so we don't wait indefinitely.
    client = genai.Client(
        api_key=API_KEY,
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(
                attempts=1
            ),
            timeout=20000,
        ),
    )

    print(f"Testing model: {MODEL}", flush=True)
    start = time.time()

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents="Reply with exactly: Gemini connection successful."
        )

        print(f"\nSuccess! Time: {time.time() - start:.2f}s")
        print(response.text)

    except Exception as error:
        print(f"\nRequest failed after {time.time() - start:.2f}s")
        print(f"Error: {type(error).__name__}: {error}")


if __name__ == "__main__":
    test_connection()
