"""Tests for Variant Generation Agent"""

import pytest
from src.agents.variant_agent import VariantGenerationAgent
from src.models import (
    PipelineState, JobDefinition, GeneratedContent, Grade, Topic, PDFType,
    ContentLength, FontSize, DifficultyLevel, Language, CurriculumContext
)


@pytest.fixture
def variant_agent():
    return VariantGenerationAgent()


@pytest.fixture
def sample_state_with_content():
    job = JobDefinition(
        grade=Grade.GRADE_3,
        topic=Topic.ESSAY,
        pdf_type=PDFType.PRACTICE_WRITING,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        output_count=3,
    )
    
    curriculum = CurriculumContext(
        grade=Grade.GRADE_3,
        min_sentence_length=5,
        max_sentence_length=12,
        vocabulary_level="intermediate",
        paragraph_complexity="moderate",
        comprehension_level="inferential",
        concepts_allowed=["nature"],
        concepts_forbidden=["death"],
        average_word_length=5,
    )
    
    base_content = GeneratedContent(
        job_id="test-job",
        variant_number=0,
        content_type=Topic.ESSAY,
        content_text="""Understanding Nature

Nature is very important. We can see nature all around us.
First, nature gives us fresh air and water.
Second, nature has beautiful animals and plants.
Finally, nature teaches us many things.
In conclusion, we should care for nature.""",
    )
    
    state = PipelineState(job_id="test-job", current_stage="variant")
    state.job_definition = job
    state.curriculum_context = curriculum
    state.generated_content = base_content
    
    return state


@pytest.mark.asyncio
async def test_variant_agent_initialization(variant_agent):
    """Test agent initialization"""
    assert variant_agent.name == "variant-generation-agent"


@pytest.mark.asyncio
async def test_variant_generation(variant_agent, sample_state_with_content):
    """Test variant generation"""
    result = await variant_agent.execute(sample_state_with_content)
    
    assert result.data is not None
    variants = result.data.content_items
    assert len(variants) >= 1


def test_similarity_calculation(variant_agent):
    """Test similarity calculation"""
    text1 = "Understanding nature is important"
    text2 = "Understanding nature is important"
    text3 = "Birds fly in the sky"
    
    sim_identical = variant_agent._calculate_similarity(text1, text2)
    sim_different = variant_agent._calculate_similarity(text1, text3)
    
    # Identical texts should have high similarity
    assert sim_identical > 0.8
    
    # Different texts should have low similarity
    assert sim_different < 0.5


def test_paraphrase_sentences(variant_agent):
    """Test sentence paraphrasing"""
    text = "First, nature is beautiful. Second, animals live in nature. Third, we need nature. Fourth, let's protect nature."
    paraphrased = variant_agent._paraphrase_sentences(text)
    
    assert len(paraphrased) > 0
    # Should contain the same core words, just potentially reordered
    assert "nature" in paraphrased
    assert "beautiful" in paraphrased or "animals" in paraphrased


def test_expand_contractions(variant_agent):
    """Test contraction expansion"""
    text = "I'm happy. You're great. Don't worry."
    expanded = variant_agent._expand_contractions(text)
    
    assert "I am" in expanded
    assert "you are" in expanded
    assert "do not" in expanded


def test_synonym_replacement(variant_agent):
    """Test synonym replacement"""
    text = "The big dog is good. It is important to help."
    replaced = variant_agent._synonym_replacement(text)
    
    assert "large" in replaced or "Big" in replaced  # big -> large
    assert "excellent" in replaced or "Good" in replaced  # good -> excellent


def test_length_consistency_check(variant_agent):
    """Test length consistency checking"""
    content1 = GeneratedContent(
        job_id="test", variant_number=1, content_type=Topic.ESSAY,
        content_text="a" * 100
    )
    content2 = GeneratedContent(
        job_id="test", variant_number=2, content_type=Topic.ESSAY,
        content_text="a" * 120
    )
    content3 = GeneratedContent(
        job_id="test", variant_number=3, content_type=Topic.ESSAY,
        content_text="a" * 1000  # Much longer, inconsistent
    )
    
    # Consistent lengths
    assert variant_agent._check_length_consistency([content1, content2]) is True
    
    # Inconsistent lengths
    assert variant_agent._check_length_consistency([content1, content3]) is False


def test_duplicate_detection(variant_agent):
    """Test duplicate detection"""
    content1 = GeneratedContent(
        job_id="test", variant_number=1, content_type=Topic.ESSAY,
        content_text="This is a unique piece of text about nature and animals."
    )
    content2 = GeneratedContent(
        job_id="test", variant_number=2, content_type=Topic.ESSAY,
        content_text="This is a unique piece of text about nature and animals."  # Exact duplicate
    )
    content3 = GeneratedContent(
        job_id="test", variant_number=3, content_type=Topic.ESSAY,
        content_text="Birds fly and sing in the beautiful forest."  # Different
    )
    
    # Duplicates should be detected
    assert variant_agent._check_for_duplicates([content1, content2]) is False
    
    # Non-duplicates should pass
    assert variant_agent._check_for_duplicates([content1, content3]) is True


def test_quality_checks(variant_agent):
    """Test quality checks"""
    content1 = GeneratedContent(
        job_id="test", variant_number=1, content_type=Topic.ESSAY,
        content_text="a" * 100
    )
    content2 = GeneratedContent(
        job_id="test", variant_number=2, content_type=Topic.ESSAY,
        content_text="a" * 120
    )
    
    checks = variant_agent._run_quality_checks([content1, content2])
    
    assert checks["total_variants"] == 2
    assert checks["all_non_empty"] is True
    assert checks["length_consistency"] is True
    assert checks["duplicate_detection"] is True
    assert checks["avg_length"] > 100
