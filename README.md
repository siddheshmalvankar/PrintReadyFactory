"""README for PrintReady AI Factory"""

# PrintReady AI Factory

Enterprise-grade autonomous educational document generation platform using multi-agent AI orchestration.

## Overview

PrintReady AI Factory generates thousands of high-quality, print-ready educational PDFs automatically. The system uses specialized AI agents coordinated through LangGraph to handle each stage of the document generation pipeline.

**Key Features:**
- 12+ specialized agents for different processing stages
- Multi-LLM support (OpenAI, Anthropic, Gemini, Ollama)
- Multi-cloud storage (S3, R2, Azure, GCS, MinIO, Local)
- Grade-specific curriculum intelligence
- Automatic variant generation with uniqueness scoring
- Professional PDF rendering for commercial printing
- Comprehensive quality assurance
- Searchable catalog indexing

## Project Structure

```
PrintReadyFactory/
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── models.py              # Data models and enums
│   ├── logging_config.py      # Structured logging setup
│   ├── llm_provider.py        # LLM factory and initialization
│   ├── storage.py             # Multi-cloud storage backends
│   ├── orchestrator.py        # LangGraph orchestration
│   ├── main.py                # Pipeline runner
│   └── agents/
│       ├── __init__.py
│       ├── base_agent.py      # Base agent class
│       ├── csv_intake_agent.py
│       ├── curriculum_agent.py
│       ├── content_agent.py
│       ├── variant_agent.py
│       ├── handwriting_agent.py
│       ├── layout_agent.py
│       ├── design_agent.py
│       ├── pdf_render_agent.py
│       ├── qa_agent.py
│       ├── metadata_agent.py
│       ├── storage_agent.py
│       └── catalog_agent.py
├── tests/
│   ├── test_agents.py
│   ├── test_orchestrator.py
│   └── test_integration.py
├── .env.example               # Example environment configuration
├── pyproject.toml             # Project dependencies
├── ARCHITECTURE.md            # Architecture documentation
└── README.md                  # This file
```

## Installation

### Prerequisites
- Python 3.11 or higher
- Virtual environment (recommended)

### Setup

1. **Clone/Extract Project**
   ```bash
   cd PrintReadyFactory
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -e .
   ```

4. **Install Development Dependencies** (Optional)
   ```bash
   pip install -e ".[dev]"
   ```

## Configuration

1. **Copy Environment Template**
   ```bash
   cp .env.example .env
   ```

2. **Configure Settings**
   ```bash
   # .env file
   LLM_PROVIDER=gemini
   LLM_MODEL=gemini-3.5-flash
   LLM_API_KEY=your_gemini_key_here
   STORAGE_BACKEND=local
   STORAGE_LOCAL_PATH=./output
   PIPELINE_LOG_LEVEL=INFO
   ```

## Usage

### Quick Start

```python
import asyncio
from src.models import (
    JobDefinition, Grade, Topic, PDFType,
    ContentLength, FontSize, DifficultyLevel, Language, Theme
)
from src.main import run_pipeline

async def main():
    job = JobDefinition(
        grade=Grade.GRADE_3,
        topic=Topic.ESSAY,
        pdf_type=PDFType.PRACTICE_WRITING,
        content_length=ContentLength.MEDIUM,
        font_size=FontSize.MEDIUM,
        difficulty_level=DifficultyLevel.EASY,
        language=Language.ENGLISH,
        theme=Theme.NATURE,
        keywords=["environment", "trees"],
        output_count=1,
    )
    
    result = await run_pipeline(job)
    print(f"Pipeline complete: {result.current_stage}")
    if result.errors:
        print(f"Errors: {result.errors}")

if __name__ == "__main__":
    asyncio.run(main())
```

### Run Pipeline

```bash
python src/main.py
```

### Run Tests

```bash
pytest tests/ -v
pytest tests/ --cov=src
```

## Configuration Options

### LLM Providers

**Google Gemini (default)**
```bash
LLM_PROVIDER=gemini
LLM_MODEL=gemini-3.5-flash
LLM_API_KEY=AIza...
```

**OpenAI**
```bash
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=sk-...
```

**Anthropic**
```bash
LLM_PROVIDER=anthropic
LLM_MODEL=claude-3-5-sonnet-20241022
LLM_API_KEY=sk-ant-...
```

**Ollama (Local)**
```bash
LLM_PROVIDER=ollama
LLM_MODEL=llama3:8b
LLM_API_BASE=http://localhost:11434
```

### Storage Backends

**Local Filesystem (default)**
```bash
STORAGE_BACKEND=local
STORAGE_LOCAL_PATH=./output
```

**AWS S3**
```bash
STORAGE_BACKEND=s3
STORAGE_BUCKET_NAME=my-bucket
STORAGE_AWS_ACCESS_KEY=AKIA...
STORAGE_AWS_SECRET_KEY=...
STORAGE_AWS_REGION=us-east-1
```

**Cloudflare R2**
```bash
STORAGE_BACKEND=s3
STORAGE_BUCKET_NAME=my-bucket
STORAGE_AWS_ACCESS_KEY=...
STORAGE_AWS_SECRET_KEY=...
```

## Architecture

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed system design, component descriptions, and extension points.

## Roadmap

### Phase 1 (Current)
- ✅ Architecture design
- ✅ Configuration system
- ✅ Base agent framework
- ⏳ CSV Intake agent
- ⏳ Curriculum agent

### Phase 2
- Content Generation agent
- Variant Generation agent
- QA agent

### Phase 3
- Handwriting Intelligence agent
- Layout agent
- Design agent

### Phase 4
- PDF Rendering agent
- Metadata agent
- Storage agent
- Catalog agent

### Phase 5
- End-to-end testing
- Performance optimization
- Scaling for 10K+ PDFs/day

## Development

### Adding a New Agent

1. Create new file in `src/agents/new_agent.py`:

```python
from src.agents.base_agent import BaseAgent, AgentResult
from src.models import PipelineState

class NewAgent(BaseAgent):
    def __init__(self):
        super().__init__("new-agent")
    
    async def execute(self, state: PipelineState) -> AgentResult:
        try:
            self._log_execution("processing")
            # Your logic here
            return AgentResult(
                success=True,
                message="Success",
                data=result_data
            )
        except Exception as e:
            self._log_error("failed", error=str(e))
            return AgentResult(success=False, message="Failed", error=str(e))
```

2. Register in `src/agents/__init__.py`
3. Add to orchestrator workflow
4. Add tests in `tests/`

## Support

For issues, questions, or contributions, please refer to the project documentation or contact the development team.

## License

[Your License Here]
