"""Tests for configuration system"""

from src.config import get_settings


def test_settings_creation():
    """Test settings object creation"""
    settings = get_settings()
    assert settings.app_name == "PrintReady AI Factory"
    assert settings.app_version == "0.1.0"


def test_llm_config(monkeypatch):
    """Test LLM configuration"""
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.setenv("LLM_MODEL", "gemini-3.5-flash")
    monkeypatch.setenv("LLM_GEMINI_MODEL", "gemini-3.5-flash")
    get_settings.cache_clear()

    settings = get_settings()
    assert settings.llm.provider == "gemini"
    assert settings.llm.model == "gemini-3.5-flash"
    assert settings.llm.temperature == 0.7

    get_settings.cache_clear()


def test_storage_config():
    """Test storage configuration"""
    settings = get_settings()
    assert settings.storage.backend == "local"


def test_pdf_config():
    """Test PDF configuration"""
    settings = get_settings()
    assert settings.pdf.dpi == 300
    assert settings.pdf.page_size == "A4"
