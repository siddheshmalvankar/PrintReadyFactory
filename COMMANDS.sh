#!/bin/bash
# PrintReady AI Factory - Quick Command Reference
# Copy & paste these commands in your terminal

# ============================================================================
# SECTION 1: ONE-TIME SETUP (First Time Only)
# ============================================================================

# Install Ollama dependency
pip install langchain-ollama -q

# Download model (4.7 GB - takes ~5 minutes)
ollama pull llama3:8b

# ============================================================================
# SECTION 2: START OLLAMA (Run in Terminal 1 - Keep Running)
# ============================================================================

ollama serve

# Expected: Listening on 127.0.0.1:11434

# ============================================================================
# SECTION 3: PREPARE ENVIRONMENT (Run in Terminal 2)
# ============================================================================

cd /Users/sidd/PycharmProjects/PythonProject/PrintReadyFactory

# Create output directory
mkdir -p output

# Set environment variables (all at once)
export LLM_PROVIDER=ollama \
  LLM_MODEL=llama3:8b \
  LLM_API_BASE=http://localhost:11434 \
  STORAGE_BACKEND=local \
  STORAGE_LOCAL_PATH=./output \
  PIPELINE_LOG_LEVEL=INFO

# ============================================================================
# SECTION 4: VERIFY SETUP
# ============================================================================

# Check Ollama is running
curl http://localhost:11434/api/tags

# Check model is available
ollama list

# Check CSV file exists
cat sample_data.csv | head -5

# ============================================================================
# SECTION 5: RUN TESTS (Optional - Verify Everything Works)
# ============================================================================

# Run quick test
python3 test_ollama_local.py

# Run all tests (should show 32/32 passing)
pytest tests/ -q

# ============================================================================
# SECTION 6: PROCESS CSV FILES
# ============================================================================

# OPTION A: Process the provided sample CSV
python3 process_csv_batch.py sample_data.csv

# OPTION B: Process a custom CSV
python3 process_csv_batch.py your_data.csv

# OPTION C: Process and save to custom output directory
STORAGE_LOCAL_PATH=/custom/path python3 process_csv_batch.py sample_data.csv

# ============================================================================
# SECTION 7: CHECK RESULTS
# ============================================================================

# List all generated files
ls -la output/

# Show directory structure
tree output/ | head -50

# Count generated files
find output -type f | wc -l

# List generated PDFs
find output -name "*.pdf" -type f | sort

# ============================================================================
# SECTION 8: CREATE CUSTOM CSV FILES
# ============================================================================

# Grade 1 Beginner Set
cat > grade_1_set.csv << 'EOF'
Grade,Topic,PDF Type,Content Length,Font Size,Difficulty Level,Language,Theme,Keywords,Output Count
Grade 1,Short Story,Worksheet,Short,Large,Easy,English,Animals,"animals,friends,fun",2
Grade 1,Reading Comprehension,Worksheet,Short,Large,Easy,English,Space,"stars,moon,sky",1
EOF

# Grade 3-5 Mixed Set
cat > grade_3_5_set.csv << 'EOF'
Grade,Topic,PDF Type,Content Length,Font Size,Difficulty Level,Language,Theme,Keywords,Output Count
Grade 3,Essay,Practice Writing,Medium,Medium,Easy,English,Nature,"trees,environment",3
Grade 4,Book Summary,Worksheet,Medium,Medium,Medium,English,Adventure,"journey,discovery",2
Grade 5,Passage Writing,Reading Comprehension,Long,Medium,Medium,English,Ocean,"sea,creatures",2
EOF

# Grade 6-8 Advanced Set
cat > grade_6_8_set.csv << 'EOF'
Grade,Topic,PDF Type,Content Length,Font Size,Difficulty Level,Language,Theme,Keywords,Output Count
Grade 6,Essay,Worksheet,Long,Small,Medium,English,Science Lab,"science,experiments",1
Grade 7,Reading Comprehension,Reading Comprehension,Long,Small,Advanced,English,Robotics,"robots,technology",2
Grade 8,Subject Topic,Worksheet,Long,Small,Advanced,English,Science Lab,"biology,chemistry",1
EOF

# Process each set
python3 process_csv_batch.py grade_1_set.csv
python3 process_csv_batch.py grade_3_5_set.csv
python3 process_csv_batch.py grade_6_8_set.csv

# ============================================================================
# SECTION 9: BATCH PROCESSING EXAMPLES
# ============================================================================

# Process 5 documents quickly (validation)
head -6 sample_data.csv | tail -5 > quick_test.csv
python3 process_csv_batch.py quick_test.csv

# Process with timing
time python3 process_csv_batch.py sample_data.csv

# Process and monitor
watch -n 5 'find output -type f | wc -l'

# ============================================================================
# SECTION 10: TROUBLESHOOTING
# ============================================================================

# Check Ollama status
curl -s http://localhost:11434/api/tags | jq '.models[].name'

# Verify model is loaded
ollama show llama3:8b | head -10

# Check disk space
du -sh output/

# View detailed output
python3 process_csv_batch.py sample_data.csv -v 2>&1 | tail -50

# List all model options
ollama list

# ============================================================================
# SECTION 11: SWITCHING MODELS (Optional)
# ============================================================================

# Switch to Mistral (faster)
ollama pull mistral:7b
export LLM_MODEL=mistral:7b
python3 process_csv_batch.py sample_data.csv

# Switch to Llama2 (higher quality)
ollama pull llama2:13b
export LLM_MODEL=llama2:13b
python3 process_csv_batch.py sample_data.csv

# Back to llama3
export LLM_MODEL=llama3:8b

# ============================================================================
# SECTION 12: ADVANCED: BATCH PROCESSING SCRIPT
# ============================================================================

# Create a shell script for repeated runs
cat > batch_runner.sh << 'SCRIPT_EOF'
#!/bin/bash
set -e

export LLM_PROVIDER=ollama
export LLM_MODEL=llama3:8b
export LLM_API_BASE=http://localhost:11434
export STORAGE_BACKEND=local
export STORAGE_LOCAL_PATH=./output

echo "🚀 Processing CSV batch..."
python3 process_csv_batch.py sample_data.csv
echo "✅ Complete!"
SCRIPT_EOF

chmod +x batch_runner.sh
./batch_runner.sh

# ============================================================================
# SECTION 13: PYTHON API (Programmatic Use)
# ============================================================================

# Example: Use PrintReady as library
python3 << 'PYTHON_EOF'
import os
os.environ["LLM_PROVIDER"] = "ollama"
os.environ["LLM_MODEL"] = "llama3:8b"
os.environ["LLM_API_BASE"] = "http://localhost:11434"
os.environ["STORAGE_BACKEND"] = "local"
os.environ["STORAGE_LOCAL_PATH"] = "./output"

import asyncio
from src.models import JobDefinition, Grade, Topic, PDFType, ContentLength, FontSize, DifficultyLevel, Language, Theme
from src.main import run_pipeline

async def generate_documents():
    jobs = [
        JobDefinition(
            grade=Grade.GRADE_1,
            topic=Topic.SHORT_STORY,
            pdf_type=PDFType.WORKSHEET,
            content_length=ContentLength.SHORT,
            font_size=FontSize.LARGE,
            difficulty_level=DifficultyLevel.EASY,
            language=Language.ENGLISH,
            theme=Theme.ANIMALS,
            keywords=["animals", "fun"],
            output_count=2,
        ),
        JobDefinition(
            grade=Grade.GRADE_5,
            topic=Topic.ESSAY,
            pdf_type=PDFType.PRACTICE_WRITING,
            content_length=ContentLength.MEDIUM,
            font_size=FontSize.MEDIUM,
            difficulty_level=DifficultyLevel.MEDIUM,
            language=Language.ENGLISH,
            theme=Theme.NATURE,
            keywords=["environment"],
            output_count=3,
        ),
    ]
    
    results = []
    for job in jobs:
        result = await run_pipeline(job)
        results.append(result)
        print(f"✅ Generated {job.grade.value} - {job.topic.value}")
    
    return results

asyncio.run(generate_documents())
PYTHON_EOF

# ============================================================================
# SECTION 14: MONITORING & LOGGING
# ============================================================================

# View detailed logs
PIPELINE_LOG_LEVEL=DEBUG python3 process_csv_batch.py sample_data.csv 2>&1 | grep -v "^$"

# Save logs to file
python3 process_csv_batch.py sample_data.csv > batch_processing.log 2>&1
tail -100 batch_processing.log

# Monitor in real-time
watch -n 1 'echo "Files: $(find output -type f | wc -l)" && echo "Size: $(du -sh output/ | cut -f1)"'

# ============================================================================
# SECTION 15: CLEAN UP
# ============================================================================

# Clear output directory
rm -rf output/*

# Reset environment
unset LLM_PROVIDER LLM_MODEL LLM_API_BASE STORAGE_BACKEND STORAGE_LOCAL_PATH

# Remove generated CSVs
rm -f grade_1_set.csv grade_3_5_set.csv grade_6_8_set.csv quick_test.csv

# ============================================================================
# QUICK COPY-PASTE: FULL WORKFLOW
# ============================================================================

# Copy everything below and run at once:

cd /Users/sidd/PycharmProjects/PythonProject/PrintReadyFactory && \
mkdir -p output && \
export LLM_PROVIDER=ollama \
  LLM_MODEL=llama3:8b \
  LLM_API_BASE=http://localhost:11434 \
  STORAGE_BACKEND=local \
  STORAGE_LOCAL_PATH=./output && \
python3 process_csv_batch.py sample_data.csv && \
echo "✅ Processing complete!" && \
echo "📁 Output: $(pwd)/output" && \
find output -type f | wc -l | xargs echo "📄 Files generated:"

# ============================================================================
# DONE! 🎉
# ============================================================================

# Your educational documents are now in the output/ directory
# Check them with: ls -la output/
