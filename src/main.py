"""Main entry point and pipeline runner"""

import asyncio
from src.models import PipelineState, JobDefinition, Grade, Topic, PDFType, ContentLength, FontSize, DifficultyLevel, Language, Theme
from src.agents import (
    CSVIntakeAgent,
    CurriculumAgent,
    ContentGenerationAgent,
    VariantGenerationAgent,
    HandwritingAgent,
    LayoutAgent,
    DesignAgent,
    PDFAgent,
    QAAgent,
    MetadataAgent,
    StorageAgent,
    CatalogAgent,
)
from src.logging_config import setup_logging, get_logger
from src.config import get_settings
from src.llm_provider import LLMProvider


logger = get_logger("main")


def build_content_agent() -> ContentGenerationAgent:
    """Create the content agent with an LLM when credentials are configured."""
    settings = get_settings()
    provider = settings.llm.provider
    provider_api_keys = {
        "gemini": [settings.llm.gemini_api_key, settings.llm.api_key],
        "openai": [settings.llm.openai_api_key, settings.llm.api_key],
        "anthropic": [settings.llm.anthropic_api_key, settings.llm.api_key],
    }
    has_cloud_key = any(bool(key) for key in provider_api_keys.get(provider, []))
    has_local_endpoint = provider == "ollama" and bool(settings.llm.api_base)

    llm_configured = has_cloud_key or has_local_endpoint

    if llm_configured:
        try:
            return ContentGenerationAgent(
                llm_provider=LLMProvider.get_llm(),
                fallback_enabled=False,
            )
        except Exception as exc:
            logger.error("llm_initialization_failed", provider=provider, error=str(exc))
            return ContentGenerationAgent(
                fallback_enabled=False,
                llm_error=str(exc),
            )

    return ContentGenerationAgent()


async def run_pipeline(job_definition: JobDefinition) -> PipelineState:
    """Run the complete PrintReady pipeline"""
    
    # Initialize state
    state = PipelineState(
        job_id=job_definition.job_id,
        current_stage="intake",
        job_definition=job_definition,
    )
    
    try:
        stages = [
            ("intake", "csv_intake_agent", CSVIntakeAgent(), "job_definition", False),
            ("curriculum", "curriculum_agent", CurriculumAgent(), "curriculum_context", False),
            ("content", "content_generation_agent", build_content_agent(), "generated_content", False),
            ("variant", "variant_generation_agent", VariantGenerationAgent(), "variants", True),
            ("handwriting", "handwriting_agent", HandwritingAgent(), "handwriting_spec", False),
            ("layout", "layout_agent", LayoutAgent(), "layout_spec", False),
            ("design", "design_agent", DesignAgent(), "design_assets", False),
            ("pdf", "pdf_agent", PDFAgent(), "pdf_documents", False),
            ("qa", "qa_agent", QAAgent(), "pdf_documents", False),
            ("metadata", "metadata_agent", MetadataAgent(), "metadata_items", False),
            ("storage", "storage_agent", StorageAgent(), "storage_paths", False),
            ("catalog", "catalog_agent", CatalogAgent(), "catalog_entries", False),
        ]

        for stage, log_name, agent, state_attr, warning_only in stages:
            logger.info(f"executing_{log_name}", job_id=state.job_id)
            result = await agent.execute(state)
            state.execution_trace.append(
                {
                    "stage": stage,
                    "agent": log_name,
                    "success": result.success,
                    "message": result.message,
                    "state_attr": state_attr,
                }
            )

            if not result.success:
                message = f"{stage.title()}: {result.error}"
                if warning_only:
                    state.warnings.append(message)
                    if result.data:
                        setattr(state, state_attr, result.data)
                else:
                    state.errors.append(message)
                    state.current_stage = stage
                    return state
            else:
                setattr(state, state_attr, result.data)

            if stage == "metadata" and state.metadata_items:
                state.metadata = state.metadata_items[0]
            if stage == "pdf" and state.pdf_documents:
                state.pdf_document = state.pdf_documents[0]
            if stage == "catalog" and state.catalog_entries:
                state.catalog_entry = state.catalog_entries[0]

            state.current_stage = stage
            logger.info("pipeline_stage_complete", stage=stage, job_id=state.job_id)
        
        return state
    
    except Exception as e:
        logger.error("pipeline_execution_failed", job_id=state.job_id, error=str(e))
        state.errors.append(f"Pipeline execution failed: {str(e)}")
        return state


async def main():
    """Main entry point"""
    setup_logging()
    
    # Example job definition
    job = JobDefinition(
        grade=Grade.GRADE_3,
        topic=Topic.ESSAY,
        pdf_type=PDFType.PRACTICE_WRITING,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        theme=Theme.NATURE,
        output_count=3,
    )
    
    logger.info("starting_pipeline", job_id=job.job_id)
    
    result = await run_pipeline(job)
    
    logger.info(
        "pipeline_complete",
        job_id=result.job_id,
        current_stage=result.current_stage,
        error_count=len(result.errors),
        warning_count=len(result.warnings),
    )
    
    if result.errors:
        logger.error("pipeline_errors", errors=result.errors)
    
    if result.warnings:
        logger.info("pipeline_warnings", warnings=result.warnings)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"Pipeline Execution Summary")
    print(f"{'='*60}")
    print(f"Job ID: {result.job_id}")
    print(f"Grade: {result.job_definition.grade.value}")
    print(f"Topic: {result.job_definition.topic.value}")
    print(f"Current Stage: {result.current_stage}")
    print(f"Status: {'✅ SUCCESS' if not result.errors else '❌ FAILED'}")
    
    if result.curriculum_context:
        print(f"\n📚 Curriculum Context:")
        print(f"  - Vocabulary: {result.curriculum_context.vocabulary_level}")
        print(f"  - Complexity: {result.curriculum_context.paragraph_complexity}")
    
    if result.generated_content:
        print(f"\n📝 Generated Content:")
        content_preview = result.generated_content.content_text[:200].replace('\n', ' ')
        print(f"  - {content_preview}...")
        print(f"  - Length: {len(result.generated_content.content_text)} characters")
    
    if result.variants:
        print(f"\n🔄 Variants Generated:")
        print(f"  - Total variants: {len(result.variants.content_items)}")
        print(f"  - Uniqueness scores: {result.variants.uniqueness_scores}")
        print(f"  - Quality checks: {result.variants.quality_checks}")
    
    if result.errors:
        print(f"\n❌ Errors:")
        for error in result.errors:
            print(f"  - {error}")
    
    if result.warnings:
        print(f"\n⚠️ Warnings:")
        for warning in result.warnings:
            print(f"  - {warning}")
    
    print(f"{'='*60}\n")
    
    return result


if __name__ == "__main__":
    asyncio.run(main())
