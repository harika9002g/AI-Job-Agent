from abc import ABC, abstractmethod


class AIProvider(ABC):
    """
    Abstract interface for all LLM providers.
    Each provider implements generate() and returns plain text.
    To add a new provider: subclass AIProvider, implement generate(),
    then swap it in services/ai/client.py.
    """

    @abstractmethod
    def generate(self, prompt: str, max_tokens: int) -> str:
        """Send a prompt and return the model's text response."""
        ...
