"""Tests for Content Generation Agent"""

import pytest
from src.agents.content_agent import ContentGenerationAgent
from src.models import (
    PipelineState, JobDefinition, Grade, Topic, PDFType,
    ContentLength, FontSize, DifficultyLevel, Language, CurriculumContext, Theme
)


@pytest.fixture
def content_agent():
    return ContentGenerationAgent()


@pytest.fixture
def sample_state():
    job = JobDefinition(
        grade=Grade.GRADE_3,
        topic=Topic.ESSAY,
        pdf_type=PDFType.PRACTICE_WRITING,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        theme=Theme.NATURE,
    )
    
    curriculum = CurriculumContext(
        grade=Grade.GRADE_3,
        min_sentence_length=5,
        max_sentence_length=12,
        vocabulary_level="intermediate",
        paragraph_complexity="moderate",
        comprehension_level="inferential",
        concepts_allowed=["nature", "environment"],
        concepts_forbidden=["death", "violence"],
        average_word_length=5,
    )
    
    state = PipelineState(job_id="test-job", current_stage="content")
    state.job_definition = job
    state.curriculum_context = curriculum
    
    return state


@pytest.mark.asyncio
async def test_content_agent_initialization(content_agent):
    """Test agent initialization"""
    assert content_agent.name == "content-generation-agent"


@pytest.mark.asyncio
async def test_content_generation_fallback(content_agent, sample_state):
    """Test fallback content generation without LLM"""
    result = await content_agent.execute(sample_state)
    
    assert result.success is True
    assert result.data is not None
    assert len(result.data.content_text) > 50
    assert result.data.job_id == "test-job"
    assert result.data.variant_number == 1
    assert result.data.content_type == Topic.ESSAY


def test_prompt_building(content_agent, sample_state):
    """Test prompt template building"""
    prompt = content_agent._build_prompt(
        sample_state.job_definition,
        sample_state.curriculum_context
    )
    
    assert "grade-3" in prompt.lower()
    assert "nature" in prompt.lower()
    assert "central subject" in prompt.lower()
    assert "intermediate" in prompt.lower()
    assert "learning tasks" in prompt.lower()
    assert "target printable length" in prompt.lower()
    assert "internal review" in prompt.lower()
    assert "avoid phrases" in prompt.lower()


def test_fallback_content_generation(content_agent, sample_state):
    """Test fallback content generation"""
    content = content_agent._generate_fallback_content(
        sample_state.job_definition,
        sample_state.curriculum_context
    )
    
    assert content is not None
    assert len(content) > 50
    assert "essay" in content.lower()
    assert "nature" in content.lower()
    assert "In conclusion" not in content


def test_content_brief_uses_topic_theme_and_difficulty_not_keywords(content_agent):
    """Legacy keywords should not guide content generation."""
    job = JobDefinition(
        grade=Grade.GRADE_4,
        topic=Topic.PASSAGE_WRITING,
        pdf_type=PDFType.WORKSHEET,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.MEDIUM,
        language=Language.ENGLISH,
        theme=Theme.OCEAN,
        keywords=["coral reefs", "sea turtles", "conservation"],
    )

    brief = content_agent._build_content_brief(job)

    assert "passage writing" in brief
    assert "ocean" in brief
    assert "medium" in brief
    assert "Central subject: medium passage writing in an ocean theme" in brief
    assert "Lesson focus: passage writing skills through an ocean context" in brief
    assert "coral reefs" not in brief
    assert "sea turtles" not in brief
    assert "conservation" not in brief
    assert "from the content type, grade, difficulty, language, and theme" in brief
    assert "do not use CSV keywords" in brief
    assert "do not add a title or extra heading" in brief


def test_subject_phrase_uses_topic_difficulty_and_theme_not_keywords(content_agent):
    """The central subject should not collapse to the keyword column."""
    job = JobDefinition(
        grade=Grade.GRADE_5,
        topic=Topic.SUBJECT_TOPIC,
        pdf_type=PDFType.READING_COMPREHENSION,
        content_length=ContentLength.LONG,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.MEDIUM,
        language=Language.ENGLISH,
        theme=Theme.ROBOTICS,
        keywords=["robots", "technology", "future"],
    )

    subject = content_agent._subject_phrase(job)

    assert subject == "medium subject topic in a robotics theme"
    assert "robots" not in subject


def test_fallback_content_is_theme_relevant_without_extra_title(content_agent):
    """Fallback content should use CSV context as a lesson, not repeat keywords as headings."""
    job = JobDefinition(
        grade=Grade.GRADE_5,
        topic=Topic.SUBJECT_TOPIC,
        pdf_type=PDFType.READING_COMPREHENSION,
        content_length=ContentLength.LONG,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.MEDIUM,
        language=Language.ENGLISH,
        theme=Theme.ROBOTICS,
        keywords=["robots", "technology", "future"],
    )
    curriculum = CurriculumContext(
        grade=Grade.GRADE_5,
        min_sentence_length=8,
        max_sentence_length=16,
        vocabulary_level="intermediate",
        paragraph_complexity="moderate",
        comprehension_level="inferential",
        concepts_allowed=["technology", "problem solving"],
        concepts_forbidden=["violence"],
        average_word_length=6,
    )

    content = content_agent._generate_fallback_content(job, curriculum)

    assert "classroom robotics lab" in content
    assert "sensors" in content
    assert "testing" in content
    assert not content.startswith("Topic Focus")
    assert "robots" not in content
    assert "technology" not in content
    assert "future" not in content


@pytest.mark.asyncio
async def test_story_generation(content_agent):
    """Test story content generation"""
    job = JobDefinition(
        grade=Grade.GRADE_1,
        topic=Topic.SHORT_STORY,
        pdf_type=PDFType.PRACTICE_WRITING,
        content_length=ContentLength.SHORT,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
    )
    
    curriculum = CurriculumContext(
        grade=Grade.GRADE_1,
        min_sentence_length=3,
        max_sentence_length=8,
        vocabulary_level="basic",
        paragraph_complexity="simple",
        comprehension_level="literal",
        concepts_allowed=["friendship", "animals"],
        concepts_forbidden=["death"],
        average_word_length=4,
    )
    
    state = PipelineState(job_id="test-job", current_stage="content")
    state.job_definition = job
    state.curriculum_context = curriculum
    
    agent = ContentGenerationAgent()
    result = await agent.execute(state)
    
    assert result.success is True
    assert "story" in result.data.content_text.lower() or "once" in result.data.content_text.lower()


def test_sketch_prompt_and_fallback_are_grade_and_theme_relevant(content_agent):
    """Sketch content should produce printable drawing guidance, not prose-only filler."""
    job = JobDefinition(
        grade=Grade.GRADE_2,
        topic=Topic.SKETCH,
        pdf_type=PDFType.WORKSHEET,
        content_length=ContentLength.SHORT,
        font_size=FontSize.LARGE,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        theme=Theme.SPACE,
    )
    curriculum = CurriculumContext(
        grade=Grade.GRADE_2,
        min_sentence_length=4,
        max_sentence_length=8,
        vocabulary_level="basic",
        paragraph_complexity="simple",
        comprehension_level="literal",
        concepts_allowed=["planets", "stars"],
        concepts_forbidden=["violence"],
        average_word_length=4,
    )

    prompt = content_agent._build_prompt(job, curriculum)
    content = content_agent._generate_fallback_content(job, curriculum)

    assert "sketch-based learning activity" in prompt
    assert "draw, trace, label" in prompt
    assert "Sketch prompt:" in content
    assert "space" in content
    assert "trace and color" in content
    assert "Labels:" in content
    assert "Learning caption:" in content


def test_biography_prompt_and_fallback_are_supported(content_agent):
    """Biography should be a first-class content type, not an essay fallback."""
    job = JobDefinition(
        grade=Grade.GRADE_6,
        topic=Topic.BIOGRAPHY,
        pdf_type=PDFType.WORKSHEET,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.MEDIUM,
        language=Language.ENGLISH,
        theme=Theme.SCIENCE_LAB,
    )
    curriculum = CurriculumContext(
        grade=Grade.GRADE_6,
        min_sentence_length=8,
        max_sentence_length=16,
        vocabulary_level="intermediate",
        paragraph_complexity="moderate",
        comprehension_level="inferential",
        concepts_allowed=["science", "evidence"],
        concepts_forbidden=["violence"],
        average_word_length=6,
    )

    prompt = content_agent._build_prompt(job, curriculum)
    content = content_agent._generate_fallback_content(job, curriculum)

    assert "educational biography" in prompt
    assert "traits, challenges, contributions" in prompt
    assert "fictional learner" in content
    assert "Rao" in content
    assert "science lab" in content
    assert "life story" in content


def test_same_sheet_generates_different_fallback_content_across_jobs(content_agent):
    """Same CSV values should still produce a fresh deterministic fallback per job run."""
    base_kwargs = dict(
        grade=Grade.GRADE_4,
        topic=Topic.ESSAY,
        pdf_type=PDFType.WORKSHEET,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.MEDIUM,
        language=Language.ENGLISH,
        theme=Theme.OCEAN,
    )
    curriculum = CurriculumContext(
        grade=Grade.GRADE_4,
        min_sentence_length=6,
        max_sentence_length=14,
        vocabulary_level="intermediate",
        paragraph_complexity="moderate",
        comprehension_level="inferential",
        concepts_allowed=["evidence", "details"],
        concepts_forbidden=["violence"],
        average_word_length=6,
    )

    first = content_agent._generate_fallback_content(
        JobDefinition(job_id="run-one", **base_kwargs),
        curriculum,
    )
    second = content_agent._generate_fallback_content(
        JobDefinition(job_id="run-two", **base_kwargs),
        curriculum,
    )

    assert first != second
    assert first.split(".")[0] != second.split(".")[0]
    assert "ocean" in first.lower()
    assert "ocean" in second.lower()
    assert len(first.split()) > 100
    assert len(second.split()) > 100


def test_reading_comprehension_has_mixed_question_types(content_agent):
    """Comprehension output should move beyond predictable literal recall."""
    job = JobDefinition(
        grade=Grade.GRADE_6,
        topic=Topic.READING_COMPREHENSION,
        pdf_type=PDFType.READING_COMPREHENSION,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.MEDIUM,
        language=Language.ENGLISH,
        theme=Theme.SCIENCE_LAB,
    )
    curriculum = CurriculumContext(
        grade=Grade.GRADE_6,
        min_sentence_length=9,
        max_sentence_length=17,
        vocabulary_level="upper-intermediate",
        paragraph_complexity="moderate",
        comprehension_level="inferential",
        concepts_allowed=["evidence", "reasoning"],
        concepts_forbidden=["violence"],
        average_word_length=6,
    )

    content = content_agent._generate_fallback_content(job, curriculum)

    assert "infer" in content.lower()
    assert "opinion" in content.lower()
    assert "what does" in content.lower()
    assert "Answer Key" in content


@pytest.mark.asyncio
async def test_configured_llm_failure_does_not_fallback(sample_state):
    """When an LLM is explicitly configured, failures should stop the content stage."""

    class FailingLLM:
        async def ainvoke(self, prompt, **kwargs):
            raise RuntimeError("bad endpoint")

    agent = ContentGenerationAgent(
        llm_provider=FailingLLM(),
        fallback_enabled=False,
    )

    result = await agent.execute(sample_state)

    assert result.success is False
    assert "Configured LLM call failed" in result.error


@pytest.mark.asyncio
async def test_llm_list_content_is_normalized(sample_state):
    """Gemini/LangChain may return message content as a list of text parts."""

    class ListContentLLM:
        async def ainvoke(self, prompt, **kwargs):
            return type(
                "Response",
                (),
                {"content": [{"type": "text", "text": "First paragraph."}, "Second paragraph."]},
            )()

    agent = ContentGenerationAgent(
        llm_provider=ListContentLLM(),
        fallback_enabled=False,
    )

    result = await agent.execute(sample_state)

    assert result.success is True
    assert result.data.content_text == "First paragraph.\nSecond paragraph."
