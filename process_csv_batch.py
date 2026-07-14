#!/usr/bin/env python3
"""
PrintReady AI Factory - CSV Batch Processing Script
Processes sample_data.csv and generates educational documents locally
"""

import asyncio
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.models import (
    JobDefinition, CSVRecord
)
from src.agents.csv_intake_agent import CSVIntakeAgent
from src.main import run_pipeline
from src.config import get_settings
from src.logging_config import setup_logging


async def process_csv_file(csv_path: str):
    """Process CSV file and generate documents"""
    setup_logging()
    settings = get_settings()
    
    print("\n" + "="*90)
    print("📊 PRINTREADY AI FACTORY - CSV BATCH PROCESSING")
    print("="*90)
    
    print(f"\n📋 Configuration:")
    print(f"   LLM Provider:      {settings.llm.provider}")
    print(f"   LLM Model:         {settings.llm.model}")
    print(f"   LLM Endpoint:      {settings.llm.api_base}")
    print(f"   Storage Backend:   {settings.storage.backend}")
    print(f"   Storage Path:      {settings.storage.local_path}")
    
    # Create output directory
    output_dir = Path(settings.storage.local_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Read CSV file
    csv_file = Path(csv_path)
    if not csv_file.exists():
        print(f"\n❌ CSV file not found: {csv_path}")
        sys.exit(1)
    
    print(f"\n📂 Processing CSV: {csv_file.absolute()}")
    
    # Parse CSV
    records = []
    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        records = list(reader)
    
    print(f"   Total Records: {len(records)}")
    print(f"\n{'='*90}")
    
    # Initialize agents
    csv_agent = CSVIntakeAgent()
    
    # Process each record
    total_docs = 0
    total_variants = 0
    successful = 0
    failed = 0
    written_files = []
    
    for idx, record in enumerate(records, 1):
        try:
            print(f"\n📄 Processing Record {idx}/{len(records)}:")
            print(f"   Grade: {record['Grade']}")
            print(f"   Topic: {record['Topic']}")
            print(f"   Type: {record['PDF Type']}")
            print(f"   Variants: {record['Output Count']}")
            
            # Convert CSV to job
            csv_record = CSVRecord(
                grade=record['Grade'],
                topic=record['Topic'],
                pdf_type=record['PDF Type'],
                content_length=record['Content Length'],
                font_size=record['Font Size'],
                difficulty_level=record['Difficulty Level'],
                language=record['Language'],
                theme=record.get('Theme'),
                keywords=None,
                output_count=int(record['Output Count'])
            )
            
            # Normalize via agent helper before running the pipeline. execute()
            # expects PipelineState, not a raw CSVRecord.
            job, validation_errors = csv_agent.normalize_csv_to_job(csv_record)
            if not isinstance(job, JobDefinition):
                error_text = "; ".join(validation_errors) if validation_errors else "unknown validation error"
                print(f"   ❌ Failed to normalize CSV record: {error_text}")
                failed += 1
                continue
            
            # Run pipeline
            result = await run_pipeline(job)
            
            if result.errors:
                print(f"   ❌ Failed: {', '.join(result.errors[:2])}")
                failed += 1
                continue

            if result.warnings:
                print(f"   ⚠️  Warnings: {', '.join(result.warnings[:2])}")
            
            # Count outputs
            if result.generated_content:
                total_docs += 1
            if result.variants:
                variant_count = len(result.variants.content_items)
                total_variants += variant_count
                print(f"   ✅ Generated: {variant_count} variants")
            else:
                print(f"   ✅ Generated: Main content")

            record_files = [Path(document.file_path) for document in result.pdf_documents]
            written_files.extend(record_files)
            if record_files:
                print(f"   💾 Saved: {len(record_files)} PDF file(s)")
            
            successful += 1
            
        except Exception as e:
            print(f"   ❌ Error: {str(e)[:100]}")
            failed += 1
    
    # Summary
    print(f"\n{'='*90}")
    print(f"📊 BATCH PROCESSING COMPLETE")
    print(f"{'='*90}")
    print(f"\n✨ Results:")
    print(f"   Total Records Processed: {len(records)}")
    print(f"   Successful: {successful} ✅")
    print(f"   Failed: {failed} ❌")
    print(f"   Documents Generated: {total_docs}")
    print(f"   Total Variants: {total_variants}")
    print(f"   PDF Files Written: {len(written_files)}")
    print(f"\n📁 Output Directory: {output_dir.absolute()}")

    print(f"\n🎉 Batch processing complete!")
    print(f"{'='*90}\n")


if __name__ == "__main__":
    csv_file = sys.argv[1] if len(sys.argv) > 1 else "sample_data.csv"
    asyncio.run(process_csv_file(csv_file))
