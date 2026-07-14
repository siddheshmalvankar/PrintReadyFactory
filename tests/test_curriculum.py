"""Tests for curriculum agent"""

import pytest
from src.agents.curriculum_agent import CurriculumAgent
from src.models import (
    PipelineState, JobDefinition, Grade, Topic, PDFType,
    ContentLength, FontSize, DifficultyLevel, Language
)


@pytest.mark.asyncio
async def test_curriculum_fetch():
    """Test curriculum context fetch"""
    agent = CurriculumAgent()
    
    job = JobDefinition(
        grade=Grade.GRADE_3,
        topic=Topic.ESSAY,
        pdf_type=PDFType.PRACTICE_WRITING,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
    )
    
    state = PipelineState(job_id="test-job", current_stage="curriculum")
    state.job_definition = job
    
    result = await agent.execute(state)
    
    assert result.success is True
    assert result.data is not None
    assert result.data.grade == Grade.GRADE_3


def test_curriculum_context():
    """Test curriculum context creation"""
    agent = CurriculumAgent()
    context = agent.get_curriculum_context(Grade.GRADE_5)
    
    assert context.grade == Grade.GRADE_5
    assert context.vocabulary_level == "intermediate"
    assert context.paragraph_complexity == "moderate"


def test_curriculum_specs_cover_all_supported_grades():
    """Every selectable grade should have its own vocabulary guidance."""
    agent = CurriculumAgent()

    for grade in Grade:
        context = agent.get_curriculum_context(grade)
        assert context.grade == grade
        assert context.vocabulary_level
        assert context.max_sentence_length >= context.min_sentence_length
