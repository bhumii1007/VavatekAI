
import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


class LLMClient:

    def __init__(self):

        self.provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        self.model = os.getenv("LLM_MODEL", "llama3.2:1b")
        self.base_url = os.getenv(
            "LLM_BASE_URL",
            "http://localhost:11434/v1"
        )

        if self.provider not in ("ollama", "openai"):
            raise ValueError("Unsupported LLM provider")

        api_key = (
            os.getenv("OPENAI_API_KEY")
            if self.provider == "openai"
            else "ollama"
        )

        if self.provider == "openai" and not api_key:
            raise ValueError("OPENAI_API_KEY is missing")

        self.client = OpenAI(
            base_url=self.base_url,
            api_key=api_key
        )

    def generate_response(self, prompt):

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0
        )

        return response.choices[0].message.content


if __name__ == "__main__":

    client = LLMClient()

    response = client.generate_response(
        "Return only JSON: {\"preference\": \"shortest\"}"
    )

    print("LLM Provider:", client.provider)
    print("LLM Model:", client.model)
    print("Response:", response)
