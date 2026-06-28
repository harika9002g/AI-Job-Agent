from config import settings
from services.ai.base import AIProvider


def _build_provider() -> AIProvider:
    if settings.gemini_api_key:
        try:
            from services.ai.providers.gemini import GeminiProvider
            return GeminiProvider(api_key=settings.gemini_api_key)
        except ImportError:
            pass  # google-generativeai not installed; fall through to MockProvider
    from services.ai.providers.mock import MockProvider
    return MockProvider()


# Active provider singleton.
# To switch providers: replace the logic in _build_provider().
provider = _build_provider()
