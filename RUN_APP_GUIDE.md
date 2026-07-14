# PrintReady Factory Execution Guide

This guide shows the practical steps to run PrintReady Factory locally, process the sample CSV, and find the generated PDFs.

## 1. Prepare Python

Use Python 3.11 or newer.

```bash
cd /Users/sidd/PycharmProjects/PythonProject/PrintReadyFactory
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

If you use `uv`, run:

```bash
uv sync
```

## 2. Configure Environment

A safe local `.env` is included. It defaults to Gemini as the provider and local filesystem storage.

```bash
cp .env.example .env
```

For Gemini content generation, edit `.env` and set one of these:

```bash
LLM_API_KEY=your_gemini_api_key
```

or:

```bash
LLM_GEMINI_API_KEY=your_gemini_api_key
```

Without an API key, the pipeline still runs using deterministic fallback content. That is useful for validating CSV input, layouts, PDF generation, storage, and catalog flow.

To use another provider, update `.env`:

```bash
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
LLM_OPENAI_API_KEY=your_openai_key
```

```bash
LLM_PROVIDER=anthropic
LLM_MODEL=claude-3-5-sonnet-20241022
LLM_ANTHROPIC_API_KEY=your_anthropic_key
```

```bash
LLM_PROVIDER=ollama
LLM_MODEL=llama3:8b
LLM_API_BASE=http://localhost:11434
```

For Ollama, start the local server before running the app:

```bash
ollama serve
ollama pull llama3:8b
```

## 3. Run One Built-In Example

This runs the example job defined in `src/main.py`.

```bash
python -m src.main
```

The command prints a pipeline summary and writes PDFs to:

```bash
./output
```

## 4. Run CSV Batch Generation

The included `sample_data.csv` contains rows for every supported generation type:

- essay
- book-summary
- passage-writing
- short-story
- subject-topic
- poem
- letter-writing
- reading-comprehension
- biography
- sketch

Run:

```bash
python process_csv_batch.py sample_data.csv
```

Each row is normalized, passed through the full pipeline, rendered as PDF, quality checked, stored locally, and cataloged.

## 5. CSV Columns

`sample_data.csv` uses these columns:

```text
Grade,Topic,PDF Type,Content Length,Font Size,Difficulty Level,Language,Theme,Output Count
```

Accepted topic examples:

```text
Essay
Book Summary
Passage Writing
Short Story
Subject Topic
Poem
Letter Writing
Reading Comprehension
Biography
Sketch
```

Accepted themes:

```text
Space
Animals
Nature
Ocean
Princess
Dinosaur
Robotics
Science Lab
Neutral
```

## 6. Verify Output

After a successful run, check:

```bash
ls output
```

The files are named with the record number, grade, topic, variant number, and a short id.

## 7. Run Tests

Use the tests to verify the app after configuration or code changes:

```bash
python -m pytest
```

## 8. Common Issues

If cloud LLM output is not used, confirm that `.env` has a real API key and that the provider matches the key.

If Ollama fails, confirm that `ollama serve` is running and the model exists locally.

If no PDFs are created, check terminal errors first, then confirm `STORAGE_BACKEND=local` and `STORAGE_LOCAL_PATH=./output`.
