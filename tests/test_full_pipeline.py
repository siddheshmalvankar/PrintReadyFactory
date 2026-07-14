"""End-to-end tests for the complete agentic pipeline"""

import pytest
from pathlib import Path

from src.config import get_settings
from src.main import run_pipeline
from src.models import (
    ContentLength,
    DifficultyLevel,
    FontSize,
    Grade,
    JobDefinition,
    Language,
    PDFType,
    Theme,
    Topic,
)


@pytest.mark.asyncio
async def test_full_pipeline_generates_pdf_artifacts(tmp_path, monkeypatch):
    """The rebuilt pipeline should run all stages and produce cataloged PDFs."""
    monkeypatch.setenv("STORAGE_LOCAL_PATH", str(tmp_path))
    get_settings.cache_clear()

    job = JobDefinition(
        grade=Grade.GRADE_2,
        topic=Topic.SHORT_STORY,
        pdf_type=PDFType.PRACTICE_WRITING,
        content_length=ContentLength.SHORT,
        font_size=FontSize.LARGE,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        theme=Theme.ANIMALS,
        output_count=2,
    )

    result = await run_pipeline(job)

    assert result.errors == []
    assert result.current_stage == "catalog"
    assert result.handwriting_spec is not None
    assert result.layout_spec is not None
    assert result.design_assets is not None
    assert len(result.pdf_documents) == 2
    assert len(result.storage_paths) == 2
    assert len(result.catalog_entries) == 2
    assert all(document.file_path.endswith(".pdf") for document in result.pdf_documents)
    assert all(document.quality_score == 1.0 for document in result.pdf_documents)
    assert all(Path(document.file_path).exists() for document in result.pdf_documents)
    assert [entry["stage"] for entry in result.execution_trace] == [
        "intake",
        "curriculum",
        "content",
        "variant",
        "handwriting",
        "layout",
        "design",
        "pdf",
        "qa",
        "metadata",
        "storage",
        "catalog",
    ]
    assert all(entry["success"] for entry in result.execution_trace)
