from dotenv import load_dotenv
from google import genai
import os

load_dotenv()

MODEL_NAME = "gemini-3.5-flash"

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

try:
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents="Tell me something interesting about cats."
    )

    print("\nGemini Response:\n")
    print(response.text)

except Exception as error:
    print("\nACTUAL GEMINI ERROR:\n")
    print(repr(error))

finally:
    client.close()