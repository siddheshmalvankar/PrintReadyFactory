"""Tests for LLM provider configuration helpers."""

import sys
import types

from src.config import get_settings
from src.llm_provider import LLMProvider


def test_default_llm_provider_uses_gemini_model(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "gemini-3.5-flash")
    monkeypatch.setenv("LLM_GEMINI_MODEL", "gemini-3.5-flash")
    get_settings.cache_clear()

    assert LLMProvider._model_for("gemini") == "gemini-3.5-flash"


def test_provider_specific_model_overrides_generic_default(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("LLM_GEMINI_MODEL", "gemini-custom")
    get_settings.cache_clear()

    assert LLMProvider._model_for("gemini") == "gemini-custom"

    get_settings.cache_clear()


def test_selected_provider_can_use_generic_model_override(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("LLM_MODEL", "gpt-custom")
    monkeypatch.setenv("LLM_GEMINI_MODEL", "gemini-3.5-flash")
    get_settings.cache_clear()

    assert LLMProvider._model_for("openai") == "gpt-custom"
    assert LLMProvider._model_for("gemini") == "gemini-3.5-flash"

    get_settings.cache_clear()


def test_gemini_allows_default_api_base():
    assert LLMProvider._is_supported_gemini_api_base(None)
    assert LLMProvider._is_supported_gemini_api_base("")
    assert LLMProvider._is_supported_gemini_api_base("https://generativelanguage.googleapis.com")
    assert LLMProvider._is_supported_gemini_api_base("https://generativelanguage.googleapis.com/")
    assert LLMProvider._is_supported_gemini_api_base("https://generativelanguage.googleapis.com/v1beta")


def test_gemini_rejects_custom_api_base(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("LLM_API_KEY", "fake-key")
    monkeypatch.setenv("LLM_API_BASE", "https://bad.example")
    get_settings.cache_clear()

    try:
        LLMProvider._get_gemini()
    except ValueError as exc:
        assert "Custom LLM_API_BASE is not supported for Gemini" in str(exc)
    else:
        raise AssertionError("Gemini provider should reject custom LLM_API_BASE")

    get_settings.cache_clear()


def test_gemini_uses_max_output_tokens(monkeypatch):
    captured_kwargs = {}

    class FakeChatGoogleGenerativeAI:
        def __init__(self, **kwargs):
            captured_kwargs.update(kwargs)

    fake_module = types.SimpleNamespace(ChatGoogleGenerativeAI=FakeChatGoogleGenerativeAI)
    monkeypatch.setitem(sys.modules, "langchain_google_genai", fake_module)
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("LLM_API_KEY", "fake-key")
    monkeypatch.setenv("LLM_API_BASE", "")
    monkeypatch.setenv("LLM_MAX_TOKENS", "1234")
    get_settings.cache_clear()

    LLMProvider._get_gemini()

    assert captured_kwargs["max_output_tokens"] == 1234
    assert "max_tokens" not in captured_kwargs

    get_settings.cache_clear()
