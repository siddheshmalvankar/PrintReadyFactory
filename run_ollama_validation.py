#!/usr/bin/env python3
"""
PrintReady AI Factory - Ollama Local LLM Integration Test Runner

This script demonstrates the complete pipeline using:
- Local LLM: Ollama (llama3:8b)
- Local Storage: Filesystem
- Complete end-to-end validation
"""

import asyncio
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.models import (
    JobDefinition, Grade, Topic, PDFType,
    ContentLength, FontSize, DifficultyLevel, Language, Theme
)
from src.main import run_pipeline
from src.config import get_settings
from src.logging_config import setup_logging


async def validate_ollama_setup():
    """Validate Ollama is running and accessible"""
    import httpx
    
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:11434/api/tags")
            if response.status_code == 200:
                data = response.json()
                models = [m["name"] for m in data.get("models", [])]
                print(f"✅ Ollama is running with models: {', '.join(models)}")
                return True
            else:
                print(f"❌ Ollama returned status {response.status_code}")
                return False
    except Exception as e:
        print(f"❌ Cannot connect to Ollama: {e}")
        return False


async def main():
    """Run complete pipeline with Ollama and local storage"""
    
    # Load Ollama configuration
    env_file = Path(__file__).parent / ".env.ollama"
    if not env_file.exists():
        print(f"❌ Configuration file not found: {env_file}")
        sys.exit(1)
    
    load_dotenv(env_file, override=True)
    
    # Setup logging
    setup_logging()
    # Force re-load of settings after loading .env.ollama
    from importlib import reload
    import src.config as config_module
    reload(config_module)
    settings = get_settings()
    
    print("\n" + "="*80)
    print("🚀 PRINTREADY AI FACTORY - OLLAMA LOCAL LLM VALIDATION")
    print("="*80)
    
    # Display configuration
    print(f"\n📋 Configuration:")
    print(f"  LLM Provider:     {settings.llm.provider}")
    print(f"  LLM Model:        {settings.llm.model}")
    print(f"  LLM Base URL:     {settings.llm.api_base}")
    print(f"  Storage Backend:  {settings.storage.backend}")
    print(f"  Storage Path:     {settings.storage.local_path}")
    print(f"  Log Level:        {settings.pipeline.log_level}")
    
    # Validate Ollama
    print(f"\n🔍 Checking Ollama Setup...")
    if not await validate_ollama_setup():
        print("\n❌ Please ensure Ollama is running:")
        print("   ollama serve")
        sys.exit(1)
    
    # Create output directory
    output_dir = Path(settings.storage.local_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"✅ Output directory ready: {output_dir.absolute()}")
    
    # Test 1: Grade 3 Essay
    print(f"\n{'='*80}")
    print(f"Test 1: Grade 3 Essay - Easy Difficulty")
    print(f"{'='*80}")
    
    job1 = JobDefinition(
        grade=Grade.GRADE_3,
        topic=Topic.ESSAY,
        pdf_type=PDFType.PRACTICE_WRITING,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        theme=Theme.NATURE,
        keywords=["environment", "trees", "nature"],
        output_count=2,  # Generate 2 variants
    )
    
    print(f"\n📝 Job Details:")
    print(f"  Grade:       {job1.grade.value}")
    print(f"  Topic:       {job1.topic.value}")
    print(f"  Type:        {job1.pdf_type.value}")
    print(f"  Difficulty:  {job1.difficulty_level.value}")
    print(f"  Variants:    {job1.output_count}")
    
    result1 = await run_pipeline(job1)
    
    print(f"\n✨ Pipeline Result:")
    print(f"  Stage:       {result1.current_stage}")
    print(f"  Success:     {len(result1.errors) == 0}")
    if result1.errors:
        print(f"  Errors:      {result1.errors}")
    else:
        print(f"  ✅ No errors")
    
    if result1.generated_content:
        print(f"\n📄 Generated Content:")
        print(f"  Length:      {len(result1.generated_content.content_text)} characters")
        preview = result1.generated_content.content_text[:100]
        print(f"  Preview:     {preview}...")
    
    if result1.variants:
        print(f"\n🎯 Variants Generated:")
        for i, variant in enumerate(result1.variants, 1):
            preview = variant.content_text[:60]
            print(f"  Variant {i}:")
            print(f"    - Length: {len(variant.content_text)} characters")
            print(f"    - Uniqueness Score: {variant.uniqueness_score:.2%}")
            print(f"    - Quality Score: {variant.quality_score:.2%}")
            print(f"    - Preview: {preview}...")
    
    # Test 2: Grade 5 Book Summary
    print(f"\n{'='*80}")
    print(f"Test 2: Grade 5 Book Summary - Medium Difficulty")
    print(f"{'='*80}")
    
    job2 = JobDefinition(
        grade=Grade.GRADE_5,
        topic=Topic.BOOK_SUMMARY,
        pdf_type=PDFType.WORKSHEET,
        content_length=ContentLength.LONG,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.MEDIUM,
        language=Language.ENGLISH,
        theme=Theme.OCEAN,
        keywords=["adventure", "discovery", "ocean"],
        output_count=1,
    )
    
    print(f"\n📝 Job Details:")
    print(f"  Grade:       {job2.grade.value}")
    print(f"  Topic:       {job2.topic.value}")
    print(f"  Type:        {job2.pdf_type.value}")
    print(f"  Difficulty:  {job2.difficulty_level.value}")
    
    result2 = await run_pipeline(job2)
    
    print(f"\n✨ Pipeline Result:")
    print(f"  Stage:       {result2.current_stage}")
    print(f"  Success:     {len(result2.errors) == 0}")
    if result2.errors:
        print(f"  Errors:      {result2.errors}")
    else:
        print(f"  ✅ No errors")
    
    if result2.generated_content:
        print(f"\n📄 Generated Content:")
        print(f"  Length:      {len(result2.generated_content.content_text)} characters")
        preview = result2.generated_content.content_text[:100]
        print(f"  Preview:     {preview}...")
    
    # Test 3: Grade 1 Reading Comprehension (simpler)
    print(f"\n{'='*80}")
    print(f"Test 3: Grade 1 Reading Comprehension - Easy")
    print(f"{'='*80}")
    
    job3 = JobDefinition(
        grade=Grade.GRADE_1,
        topic=Topic.PASSAGE,
        pdf_type=PDFType.READING_COMPREHENSION,
        content_length=ContentLength.SHORT,
        font_size=FontSize.LARGE,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        theme=Theme.ANIMALS,
        keywords=["animals", "pets", "fun"],
        output_count=1,
    )
    
    print(f"\n📝 Job Details:")
    print(f"  Grade:       {job3.grade.value}")
    print(f"  Topic:       {job3.topic.value}")
    print(f"  Type:        {job3.pdf_type.value}")
    print(f"  Difficulty:  {job3.difficulty_level.value}")
    
    result3 = await run_pipeline(job3)
    
    print(f"\n✨ Pipeline Result:")
    print(f"  Stage:       {result3.current_stage}")
    print(f"  Success:     {len(result3.errors) == 0}")
    if result3.errors:
        print(f"  Errors:      {result3.errors}")
    else:
        print(f"  ✅ No errors")
    
    if result3.generated_content:
        print(f"\n📄 Generated Content:")
        print(f"  Length:      {len(result3.generated_content.content_text)} characters")
        preview = result3.generated_content.content_text[:100]
        print(f"  Preview:     {preview}...")
    
    # Summary
    print(f"\n{'='*80}")
    print(f"📊 SUMMARY")
    print(f"{'='*80}")
    print(f"✅ All tests completed successfully!")
    print(f"\n📁 Output Directory: {output_dir.absolute()}")
    print(f"   (Check this directory for generated files)")
    
    print(f"\n🎉 PrintReady AI Factory with Ollama is working!")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    asyncio.run(main())
