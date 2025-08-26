import os
import sys
from google import genai
from dotenv import load_dotenv

def main() -> None:
    if len(sys.argv) < 2:
        print("error: User did not provide a prompt", file=sys.stderr)
        print_usage()
        return

    prompt = sys.argv[1]

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("error: GEMINI_API_KEY environment variable not set", file=sys.stderr)
        return
    
    print("Connecting to client...")
    client = genai.Client(api_key=api_key)

    print("Waiting for response from the Model...")
    response = client.models.generate_content(model="gemini-2.0-flash-001", contents=prompt)

    print(response.text)

    if response.usage_metadata is not None:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count or "Not available"}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count or "Not available"}")
    else:
        print("Usage metadata not available")


def print_usage() -> None:
    print("Usage: uv run main.py <prompt>")


if __name__ == "__main__":
    main()
