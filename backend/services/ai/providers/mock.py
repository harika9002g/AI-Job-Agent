from services.ai.base import AIProvider


class MockProvider(AIProvider):
    """
    Stub provider used when no API key is configured.
    Returns clearly labelled placeholder text so the rest of the pipeline
    can run end-to-end without a live model.
    """

    def generate(self, prompt: str, max_tokens: int) -> str:
        return (
            "[MockProvider] No GEMINI_API_KEY set. "
            "This is placeholder text returned instead of a real model response."
        )
