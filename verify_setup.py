#!/usr/bin/env python3
"""Verify PrintReady Factory setup"""

import sys
sys.path.insert(0, '.')

from src.config import get_settings
from src.models import Grade, Topic, PDFType, ContentLength, FontSize, DifficultyLevel, Language, JobDefinition, PipelineState
from src.agents import CSVIntakeAgent, CurriculumAgent

def main():
    # Test configuration
    settings = get_settings()
    print(f"✅ Configuration loaded: {settings.app_name}")
    print(f"   - Version: {settings.app_version}")
    print(f"   - LLM Provider: {settings.llm.provider}")
    print(f"   - Storage Backend: {settings.storage.backend}")
    
    # Test enums
    print("\n✅ Enums verified:")
    print(f"   - Grade.GRADE_3: {Grade.GRADE_3.value}")
    print(f"   - Topic.ESSAY: {Topic.ESSAY.value}")
    print(f"   - PDFType.PRACTICE_WRITING: {PDFType.PRACTICE_WRITING.value}")
    
    # Test models
    job = JobDefinition(
        grade=Grade.GRADE_3,
        topic=Topic.ESSAY,
        pdf_type=PDFType.PRACTICE_WRITING,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
    )
    print(f"\n✅ JobDefinition created: {job.job_id}")
    
    state = PipelineState(job_id='test', current_stage='intake', job_definition=job)
    print(f"✅ PipelineState created: {state.job_id}")
    
    # Test agents
    csv_agent = CSVIntakeAgent()
    print(f"\n✅ CSVIntakeAgent initialized: {csv_agent.name}")
    
    curr_agent = CurriculumAgent()
    print(f"✅ CurriculumAgent initialized: {curr_agent.name}")
    
    # Test curriculum data
    curriculum = curr_agent.get_curriculum_context(Grade.GRADE_5)
    print(f"\n✅ Curriculum data loaded for Grade 5:")
    print(f"   - Vocabulary Level: {curriculum.vocabulary_level}")
    print(f"   - Paragraph Complexity: {curriculum.paragraph_complexity}")
    print(f"   - Comprehension Level: {curriculum.comprehension_level}")
    
    print("\n✨ All systems verified successfully!")
    print("\nProject Structure:")
    print("  src/")
    print("    ├── config.py (Configuration)")
    print("    ├── models.py (Data models)")
    print("    ├── logging_config.py (Logging setup)")
    print("    ├── llm_provider.py (LLM factory)")
    print("    ├── storage.py (Storage backends)")
    print("    ├── orchestrator.py (LangGraph workflow)")
    print("    ├── main.py (Pipeline runner)")
    print("    └── agents/")
    print("        ├── base_agent.py (Base class)")
    print("        ├── csv_intake_agent.py")
    print("        └── curriculum_agent.py")
    print("\nNext: Implement content generation agent and expand curriculum mappings")

if __name__ == '__main__':
    main()
