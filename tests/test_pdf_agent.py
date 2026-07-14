"""Tests for PDF rendering behavior."""

import pytest

from src.agents.pdf_agent import PDFAgent
from src.config import get_settings
from src.models import (
    ContentLength,
    DesignAssets,
    DifficultyLevel,
    FontSize,
    GeneratedContent,
    Grade,
    JobDefinition,
    Language,
    LayoutSpec,
    PDFType,
    PipelineState,
    Theme,
    Topic,
)


@pytest.mark.asyncio
async def test_sketch_pdf_renders_drawing_instead_of_prompt_text(tmp_path, monkeypatch):
    monkeypatch.setenv("STORAGE_LOCAL_PATH", str(tmp_path))
    get_settings.cache_clear()

    job = JobDefinition(
        grade=Grade.GRADE_3,
        topic=Topic.SKETCH,
        pdf_type=PDFType.WORKSHEET,
        content_length=ContentLength.SHORT,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        theme=Theme.SPACE,
    )
    state = PipelineState(job_id=job.job_id, current_stage="pdf", job_definition=job)
    state.generated_content = GeneratedContent(
        job_id=job.job_id,
        variant_number=1,
        content_type=Topic.SKETCH,
        content_text="SHOULD_NOT_RENDER_TEXT Sketch prompt: draw a planet.",
    )
    state.layout_spec = LayoutSpec(
        page_count=1,
        lines_per_page=18,
        line_height=0.5,
        margin_top=0.5,
        margin_bottom=0.5,
        margin_left=0.75,
        margin_right=0.75,
        content_width=6.77,
        content_height=10.69,
        page_size="A4",
    )
    state.design_assets = DesignAssets(
        theme=Theme.SPACE,
        border_style="rounded",
        header_style="simple",
        footer_style="simple",
        icon_set="space",
        color_scheme={"accent": "#2563eb"},
        accent_color="#2563eb",
    )

    result = await PDFAgent().execute(state)

    assert result.success is True
    pdf_path = tmp_path / result.data[0].file_path.split("/")[-1]
    pdf_bytes = pdf_path.read_bytes()
    assert len(pdf_bytes) > 1000
    assert b"SHOULD_NOT_RENDER_TEXT" not in pdf_bytes

    get_settings.cache_clear()
