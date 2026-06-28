from google import genai
from google.genai import types

from services.ai.base import AIProvider

MODEL = "gemini-2.5-flash"


class GeminiProvider(AIProvider):
    def __init__(self, api_key: str):
        self._client = genai.Client(api_key=api_key)

    def generate(self, prompt: str, max_tokens: int) -> str:
        response = self._client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(max_output_tokens=max_tokens),
        )
        return response.text.strip()
