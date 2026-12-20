import os 
from dotenv import load_dotenv
from google import genai
from google.genai import types


def main():
    load_dotenv()
    api_key = os.getenv("API_KEY")
    
    if not api_key:
        raise ValueError("API_KEY not found in environment variables.")
    
    client = genai.Client(
        api_key=api_key
    )

    response = client.models.generate_content(
        model="gemini-4-hydrogen",
        contents="what is AI engineering?"
    )

    print(response.text)

if __name__ == "__main__":
    main()