"""Tests for the CSV batch runner summary accounting."""

from types import SimpleNamespace

import pytest

import process_csv_batch
from src.config import get_settings


def _write_csv(path):
    path.write_text(
        "\n".join(
            [
                "Grade,Topic,PDF Type,Content Length,Font Size,Difficulty Level,Language,Theme,Output Count",
                "Grade 3,Essay,Worksheet,Short,Medium,Easy,English,Nature,1",
            ]
        )
        + "\n"
    )


@pytest.mark.asyncio
async def test_batch_marks_pipeline_errors_as_failed(tmp_path, monkeypatch, capsys):
    """Records with pipeline errors should not be counted as successful."""
    csv_path = tmp_path / "batch.csv"
    _write_csv(csv_path)
    monkeypatch.setenv("STORAGE_LOCAL_PATH", str(tmp_path / "output"))
    get_settings.cache_clear()

    async def failing_pipeline(job):
        return SimpleNamespace(
            errors=["Content: LLM initialization failed"],
            warnings=[],
            generated_content=None,
            variants=None,
            pdf_documents=[],
        )

    monkeypatch.setattr(process_csv_batch, "run_pipeline", failing_pipeline)

    await process_csv_batch.process_csv_file(str(csv_path))

    output = capsys.readouterr().out
    assert "Failed: Content: LLM initialization failed" in output
    assert "Successful: 0" in output
    assert "Failed: 1" in output


@pytest.mark.asyncio
async def test_batch_counts_warning_only_results_as_success(tmp_path, monkeypatch, capsys):
    """Non-fatal warnings should still allow a record to count as successful."""
    csv_path = tmp_path / "batch.csv"
    _write_csv(csv_path)
    monkeypatch.setenv("STORAGE_LOCAL_PATH", str(tmp_path / "output"))
    get_settings.cache_clear()

    async def warning_pipeline(job):
        return SimpleNamespace(
            errors=[],
            warnings=["Variant: Quality threshold not met"],
            generated_content=object(),
            variants=None,
            pdf_documents=[],
        )

    monkeypatch.setattr(process_csv_batch, "run_pipeline", warning_pipeline)

    await process_csv_batch.process_csv_file(str(csv_path))

    output = capsys.readouterr().out
    assert "Warnings: Variant: Quality threshold not met" in output
    assert "Successful: 1" in output
    assert "Failed: 0" in output
