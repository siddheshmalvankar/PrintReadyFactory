"""LLM Provider Factory"""

from typing import Optional
from src.config import get_settings


class LLMProvider:
    """Factory for creating LLM instances"""

    GEMINI_DEFAULT_API_BASES = {
        "https://generativelanguage.googleapis.com",
        "https://generativelanguage.googleapis.com/v1",
        "https://generativelanguage.googleapis.com/v1beta",
    }

    DEFAULT_MODELS = {
        "openai": "gpt-4o-mini",
        "anthropic": "claude-3-5-sonnet-20241022",
        "gemini": "gemini-3.5-flash",
        "ollama": "llama3:8b",
    }
    
    @staticmethod
    def get_llm(provider: Optional[str] = None):
        """Get LLM instance based on configuration"""
        settings = get_settings()
        provider = (provider or settings.llm.provider).lower()
        
        if provider == "openai":
            return LLMProvider._get_openai()
        elif provider == "anthropic":
            return LLMProvider._get_anthropic()
        elif provider == "gemini":
            return LLMProvider._get_gemini()
        elif provider == "ollama":
            return LLMProvider._get_ollama()
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")
    
    @staticmethod
    def _get_openai():
        """Initialize OpenAI LLM"""
        try:
            from langchain_openai import ChatOpenAI
            settings = get_settings()
            return ChatOpenAI(
                model=LLMProvider._model_for("openai"),
                temperature=settings.llm.temperature,
                max_tokens=settings.llm.max_tokens,
                api_key=settings.llm.openai_api_key or settings.llm.api_key,
                base_url=settings.llm.api_base,
                timeout=settings.llm.timeout,
            )
        except ImportError:
            raise ImportError("langchain-openai not installed. Install with: pip install langchain-openai")
    
    @staticmethod
    def _get_anthropic():
        """Initialize Anthropic LLM"""
        try:
            from langchain_anthropic import ChatAnthropic
            settings = get_settings()
            return ChatAnthropic(
                model=LLMProvider._model_for("anthropic"),
                temperature=settings.llm.temperature,
                max_tokens=settings.llm.max_tokens,
                api_key=settings.llm.anthropic_api_key or settings.llm.api_key,
                timeout=settings.llm.timeout,
            )
        except ImportError:
            raise ImportError("langchain-anthropic not installed. Install with: pip install langchain-anthropic")
    
    @staticmethod
    def _get_gemini():
        """Initialize Google Gemini LLM"""
        settings = get_settings()
        if not LLMProvider._is_supported_gemini_api_base(settings.llm.api_base):
            raise ValueError(
                "Custom LLM_API_BASE is not supported for Gemini in this app. "
                "Use the default Google Gemini endpoint, unset LLM_API_BASE, "
                "or use LLM_PROVIDER=ollama/openai for custom endpoints."
            )
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            return ChatGoogleGenerativeAI(
                model=LLMProvider._model_for("gemini"),
                temperature=settings.llm.temperature,
                max_output_tokens=settings.llm.max_tokens,
                google_api_key=settings.llm.gemini_api_key or settings.llm.api_key,
                timeout=settings.llm.timeout,
            )
        except ImportError:
            raise ImportError("langchain-google-genai not installed. Install with: pip install langchain-google-genai")

    @staticmethod
    def _is_supported_gemini_api_base(api_base: Optional[str]) -> bool:
        """Gemini uses the SDK default endpoint; official defaults are allowed as no-ops."""
        if not api_base:
            return True
        normalized = api_base.strip().rstrip("/")
        return normalized in LLMProvider.GEMINI_DEFAULT_API_BASES
    
    @staticmethod
    def _get_ollama():
        """Initialize Ollama LLM"""
        try:
            from langchain_ollama import ChatOllama
            settings = get_settings()
            return ChatOllama(
                model=LLMProvider._model_for("ollama"),
                base_url=settings.llm.api_base or "http://localhost:11434",
                temperature=settings.llm.temperature,
                num_predict=settings.llm.max_tokens,
            )
        except ImportError:
            raise ImportError("langchain-ollama not installed")

    @staticmethod
    def _model_for(provider: str) -> str:
        """Return provider-specific model overrides without breaking LLM_MODEL."""
        settings = get_settings()
        provider_model = getattr(settings.llm, f"{provider}_model", None)
        default_model = LLMProvider.DEFAULT_MODELS[provider]
        if provider_model and provider_model != default_model:
            return provider_model
        if provider == settings.llm.provider and settings.llm.model:
            return settings.llm.model
        return provider_model or default_model
