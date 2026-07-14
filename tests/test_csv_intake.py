"""Tests for CSV Intake Agent"""

import pytest
from src.agents.csv_intake_agent import CSVIntakeAgent
from src.models import (
    CSVRecord, Grade, Topic, PDFType, ContentLength,
    FontSize, DifficultyLevel, Language, Theme
)


@pytest.fixture
def csv_agent():
    return CSVIntakeAgent()


def test_csv_agent_initialization(csv_agent):
    """Test agent initialization"""
    assert csv_agent.name == "csv-intake-agent"


def test_normalize_grade_valid(csv_agent):
    """Test grade normalization"""
    assert csv_agent.normalize_grade("Grade 3") == Grade.GRADE_3
    assert csv_agent.normalize_grade("grade3") == Grade.GRADE_3
    assert csv_agent.normalize_grade("3rd") == Grade.GRADE_3
    assert csv_agent.normalize_grade("kg") == Grade.KG
    assert csv_agent.normalize_grade("pre-k") == Grade.PRE_K


def test_normalize_grade_invalid(csv_agent):
    """Test invalid grade normalization"""
    assert csv_agent.normalize_grade("Grade 99") is None
    assert csv_agent.normalize_grade("invalid") is None


def test_normalize_topic_valid(csv_agent):
    """Test topic normalization"""
    assert csv_agent.normalize_topic("Essay") == Topic.ESSAY
    assert csv_agent.normalize_topic("short story") == Topic.SHORT_STORY
    assert csv_agent.normalize_topic("book summary") == Topic.BOOK_SUMMARY
    assert csv_agent.normalize_topic("reading comprehension") == Topic.READING_COMPREHENSION
    assert csv_agent.normalize_topic("biography") == Topic.BIOGRAPHY
    assert csv_agent.normalize_topic("sketch") == Topic.SKETCH
    assert csv_agent.normalize_topic("sketch based") == Topic.SKETCH


def test_normalize_pdf_type_valid(csv_agent):
    """Test PDF type normalization"""
    assert csv_agent.normalize_pdf_type("cursive") == PDFType.CURSIVE_HANDWRITING
    assert csv_agent.normalize_pdf_type("practice writing") == PDFType.PRACTICE_WRITING
    assert csv_agent.normalize_pdf_type("tracing") == PDFType.NORMAL_TRACING
    assert csv_agent.normalize_pdf_type("worksheet") == PDFType.WORKSHEET


def test_normalize_content_length(csv_agent):
    """Test content length normalization"""
    assert csv_agent.normalize_content_length("short") == ContentLength.SHORT
    assert csv_agent.normalize_content_length("medium") == ContentLength.MEDIUM
    assert csv_agent.normalize_content_length("25 lines") == ContentLength.MEDIUM
    assert csv_agent.normalize_content_length("long") == ContentLength.LONG


def test_normalize_font_size(csv_agent):
    """Test font size normalization"""
    assert csv_agent.normalize_font_size("small") == FontSize.SMALL
    assert csv_agent.normalize_font_size("s") == FontSize.SMALL
    assert csv_agent.normalize_font_size("medium") == FontSize.MEDIUM
    assert csv_agent.normalize_font_size("large") == FontSize.LARGE


def test_normalize_theme(csv_agent):
    """Test theme normalization"""
    assert csv_agent.normalize_theme("space") == Theme.SPACE
    assert csv_agent.normalize_theme("animals") == Theme.ANIMALS
    assert csv_agent.normalize_theme("nature") == Theme.NATURE
    assert csv_agent.normalize_theme("") == Theme.NEUTRAL
    assert csv_agent.normalize_theme("invalid") == Theme.NEUTRAL


def test_validate_record_valid(csv_agent):
    """Test record validation"""
    record = CSVRecord(
        grade="Grade 3",
        topic="Essay",
        pdf_type="Practice Writing",
        content_length="Medium",
        font_size="Medium",
        difficulty_level="Easy",
        language="English",
    )
    
    is_valid, error = csv_agent.validate_record(record)
    assert is_valid is True
    assert error is None


def test_validate_record_missing_field(csv_agent):
    """Test record validation with missing field"""
    record = CSVRecord(
        grade="Grade 3",
        topic="",  # Missing
        pdf_type="Practice Writing",
        content_length="Medium",
        font_size="Medium",
        difficulty_level="Easy",
        language="English",
    )
    
    is_valid, error = csv_agent.validate_record(record)
    assert is_valid is False
    assert "topic" in error


def test_normalize_csv_to_job_valid(csv_agent):
    """Test CSV to JobDefinition conversion"""
    record = CSVRecord(
        grade="Grade 3",
        topic="Essay",
        pdf_type="Practice Writing",
        content_length="Medium",
        font_size="Medium",
        difficulty_level="Easy",
        language="English",
        theme="Nature",
        keywords="environment;trees;nature",
        output_count=5,
    )
    
    job, errors = csv_agent.normalize_csv_to_job(record)
    
    assert job is not None
    assert len(errors) == 0
    assert job.grade == Grade.GRADE_3
    assert job.topic == Topic.ESSAY
    assert job.pdf_type == PDFType.PRACTICE_WRITING
    assert job.content_length == ContentLength.MEDIUM
    assert job.font_size == FontSize.MEDIUM
    assert job.difficulty_level == DifficultyLevel.EASY
    assert job.language == Language.ENGLISH
    assert job.theme == Theme.NATURE
    assert job.keywords == ["environment", "trees", "nature"]
    assert job.output_count == 5


def test_normalize_csv_to_job_accepts_legacy_comma_separated_keywords(csv_agent):
    """Legacy CSV files may still include comma-separated keywords."""
    record = CSVRecord(
        grade="Grade 5",
        topic="Subject Topic",
        pdf_type="Reading Comprehension",
        content_length="Long",
        font_size="Medium",
        difficulty_level="Medium",
        language="English",
        theme="Robotics",
        keywords="robots,technology,future",
        output_count=1,
    )

    job, errors = csv_agent.normalize_csv_to_job(record)

    assert job is not None
    assert errors == []
    assert job.keywords == ["robots", "technology", "future"]


def test_normalize_csv_to_job_invalid(csv_agent):
    """Test CSV to JobDefinition conversion with errors"""
    record = CSVRecord(
        grade="Invalid",
        topic="Essay",
        pdf_type="Invalid PDF",
        content_length="Medium",
        font_size="Medium",
        difficulty_level="Easy",
        language="English",
    )
    
    job, errors = csv_agent.normalize_csv_to_job(record)
    
    assert job is None
    assert len(errors) > 0
    assert any("grade" in e.lower() for e in errors)
    assert any("pdf_type" in e.lower() for e in errors)
