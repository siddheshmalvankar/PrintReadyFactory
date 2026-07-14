"""Pytest configuration"""

import pytest
import os
from pathlib import Path
from src.config import get_settings


def pytest_configure(config):
    """Configure pytest"""
    # Set up test environment
    os.environ["PIPELINE_LOG_LEVEL"] = "DEBUG"
    os.environ["APP_DEBUG"] = "true"
    os.environ["LLM_PROVIDER"] = "local"
    os.environ["LLM_API_KEY"] = ""
    os.environ["LLM_GEMINI_API_KEY"] = ""
    os.environ["LLM_OPENAI_API_KEY"] = ""
    os.environ["LLM_ANTHROPIC_API_KEY"] = ""
    os.environ["LLM_API_BASE"] = ""


@pytest.fixture(autouse=True)
def isolate_llm_settings(monkeypatch):
    """Keep tests from accidentally using the developer's real .env LLM."""
    monkeypatch.setenv("LLM_PROVIDER", "local")
    monkeypatch.setenv("LLM_API_KEY", "")
    monkeypatch.setenv("LLM_GEMINI_API_KEY", "")
    monkeypatch.setenv("LLM_OPENAI_API_KEY", "")
    monkeypatch.setenv("LLM_ANTHROPIC_API_KEY", "")
    monkeypatch.setenv("LLM_API_BASE", "")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
def test_output_dir(tmp_path):
    """Provide temporary output directory"""
    return str(tmp_path)
