#!/usr/bin/env python3
"""
PrintReady AI Factory - Local Ollama + Local Storage Test
Demonstrates complete end-to-end pipeline with Ollama
"""

import asyncio
import os
import sys
from pathlib import Path

# Set environment variables BEFORE any imports
os.environ["LLM_PROVIDER"] = "ollama"
os.environ["LLM_MODEL"] = "llama3:8b"
os.environ["LLM_API_BASE"] = "http://localhost:11434"
os.environ["LLM_TEMPERATURE"] = "0.7"
os.environ["STORAGE_BACKEND"] = "local"
os.environ["STORAGE_LOCAL_PATH"] = "./output"
os.environ["PIPELINE_LOG_LEVEL"] = "INFO"

# Now import after env vars are set
sys.path.insert(0, str(Path(__file__).parent))

from src.models import (
    JobDefinition, Grade, Topic, PDFType,
    ContentLength, FontSize, DifficultyLevel, Language, Theme
)
from src.main import run_pipeline
from src.config import get_settings
from src.logging_config import setup_logging


async def validate_ollama():
    """Validate Ollama is running"""
    import httpx
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:11434/api/tags")
            if response.status_code == 200:
                data = response.json()
                models = [m["name"] for m in data.get("models", [])]
                print(f"✅ Ollama running with: {', '.join(models)}")
                return True
    except Exception as e:
        print(f"❌ Cannot connect to Ollama at http://localhost:11434: {e}")
        return False


async def main():
    """Run complete validation"""
    setup_logging()
    settings = get_settings()
    
    print("\n" + "="*80)
    print("🚀 PRINTREADY AI FACTORY - OLLAMA + LOCAL STORAGE VALIDATION")
    print("="*80)
    
    print(f"\n📋 Configuration Loaded:")
    print(f"  LLM Provider:      {settings.llm.provider}")
    print(f"  LLM Model:         {settings.llm.model}")
    print(f"  LLM Base URL:      {settings.llm.api_base}")
    print(f"  Storage Backend:   {settings.storage.backend}")
    print(f"  Storage Location:  {Path(settings.storage.local_path).absolute()}")
    
    # Validate Ollama
    print(f"\n🔍 Validating Ollama Setup...")
    if not await validate_ollama():
        print("\n❌ Please start Ollama with: ollama serve")
        sys.exit(1)
    
    # Create output directory
    output_dir = Path(settings.storage.local_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"✅ Output directory: {output_dir.absolute()}")
    
    # Test 1: Grade 3 Essay
    print(f"\n{'='*80}")
    print("Test 1️⃣  : Grade 3 Essay (Easy)")
    print(f"{'='*80}\n")
    
    job1 = JobDefinition(
        grade=Grade.GRADE_3,
        topic=Topic.ESSAY,
        pdf_type=PDFType.PRACTICE_WRITING,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        theme=Theme.NATURE,
        keywords=["environment", "trees"],
        output_count=2,
    )
    
    print(f"📝 Request:")
    print(f"   Grade: {job1.grade.value}")
    print(f"   Topic: {job1.topic.value}")
    print(f"   Type: {job1.pdf_type.value}")
    print(f"   Variants: {job1.output_count}")
    
    result1 = await run_pipeline(job1)
    
    print(f"\n✨ Results:")
    print(f"   Pipeline Stage: {result1.current_stage}")
    print(f"   Errors: {len(result1.errors)}")
    
    if result1.generated_content:
        content = result1.generated_content.content_text
        print(f"\n📄 Main Content ({len(content)} chars):")
        print(f"   {content[:150]}...")
    
    if result1.variants:
        print(f"\n🎯 Generated {len(result1.variants.content_items)} Variants:")
        for i, v in enumerate(result1.variants.content_items, 1):
            print(f"   Variant {i}: {len(v.content_text)} chars | Uniqueness: {result1.variants.uniqueness_scores.get(f'variant_{i}', 0):.1%}")
    
    # Test 2: Grade 5 Passage
    print(f"\n{'='*80}")
    print("Test 2️⃣  : Grade 5 Reading Passage (Medium)")
    print(f"{'='*80}\n")
    
    job2 = JobDefinition(
        grade=Grade.GRADE_5,
        topic=Topic.PASSAGE_WRITING,
        pdf_type=PDFType.READING_COMPREHENSION,
        content_length=ContentLength.LONG,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.MEDIUM,
        language=Language.ENGLISH,
        theme=Theme.OCEAN,
        keywords=["adventure"],
        output_count=1,
    )
    
    print(f"📝 Request:")
    print(f"   Grade: {job2.grade.value}")
    print(f"   Topic: {job2.topic.value}")
    print(f"   Type: {job2.pdf_type.value}")
    
    result2 = await run_pipeline(job2)
    
    print(f"\n✨ Results:")
    print(f"   Pipeline Stage: {result2.current_stage}")
    print(f"   Errors: {len(result2.errors)}")
    
    if result2.generated_content:
        content = result2.generated_content.content_text
        print(f"\n📄 Content ({len(content)} chars):")
        print(f"   {content[:150]}...")
    
    # Test 3: Grade 1 Story
    print(f"\n{'='*80}")
    print("Test 3️⃣  : Grade 1 Short Story (Easy)")
    print(f"{'='*80}\n")
    
    job3 = JobDefinition(
        grade=Grade.GRADE_1,
        topic=Topic.SHORT_STORY,
        pdf_type=PDFType.WORKSHEET,
        content_length=ContentLength.SHORT,
        font_size=FontSize.LARGE,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        theme=Theme.ANIMALS,
        keywords=["animals", "fun"],
        output_count=1,
    )
    
    print(f"📝 Request:")
    print(f"   Grade: {job3.grade.value}")
    print(f"   Topic: {job3.topic.value}")
    print(f"   Type: {job3.pdf_type.value}")
    
    result3 = await run_pipeline(job3)
    
    print(f"\n✨ Results:")
    print(f"   Pipeline Stage: {result3.current_stage}")
    print(f"   Errors: {len(result3.errors)}")
    
    if result3.generated_content:
        content = result3.generated_content.content_text
        print(f"\n📄 Content ({len(content)} chars):")
        print(f"   {content[:150]}...")
    
    # Summary
    print(f"\n{'='*80}")
    print("✅ VALIDATION COMPLETE")
    print(f"{'='*80}\n")
    
    print(f"📊 Summary:")
    print(f"   Test 1 - Grade 3 Essay:         {'✅ PASSED' if not result1.errors else '❌ FAILED'}")
    print(f"   Test 2 - Grade 5 Passage:       {'✅ PASSED' if not result2.errors else '❌ FAILED'}")
    print(f"   Test 3 - Grade 1 Story:         {'✅ PASSED' if not result3.errors else '❌ FAILED'}")
    
    print(f"\n🎉 PrintReady AI Factory with local Ollama is working!")
    print(f"📁 Output: {output_dir.absolute()}\n")


if __name__ == "__main__":
    asyncio.run(main())
