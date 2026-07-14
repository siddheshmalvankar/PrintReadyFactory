"""Architecture Documentation"""

# PrintReady AI Factory - Architecture Overview

## System Design

PrintReady AI Factory is an enterprise-grade, multi-agent orchestration platform for autonomous educational document generation. The system is designed for scalability, reliability, and extensibility.

### Architecture Layers

```
┌─────────────────────────────────────────────┐
│        Input (CSV Files)                    │
└─────────────┬───────────────────────────────┘
              │
┌─────────────▼───────────────────────────────┐
│  LangGraph Orchestration Layer              │
│  - Agent Coordination                       │
│  - State Management                         │
│  - Error Handling & Retry                   │
└─────────────┬───────────────────────────────┘
              │
┌─────────────▼───────────────────────────────┐
│  Agent Processing Layer                     │
│  ┌─────────────────────────────────────┐   │
│  │ 1. CSV Intake Agent                 │   │
│  │ 2. Curriculum Agent                 │   │
│  │ 3. Content Generation Agent         │   │
│  │ 4. Variant Generation Agent         │   │
│  │ 5. Handwriting Intelligence Agent   │   │
│  │ 6. Layout Agent                     │   │
│  │ 7. Design Agent                     │   │
│  │ 8. PDF Rendering Agent              │   │
│  │ 9. QA Agent                         │   │
│  │ 10. Metadata Agent                  │   │
│  │ 11. Storage Agent                   │   │
│  │ 12. Catalog Agent                   │   │
│  └─────────────────────────────────────┘   │
└─────────────┬───────────────────────────────┘
              │
┌─────────────▼───────────────────────────────┐
│  LLM Integration Layer                      │
│  - OpenAI / Anthropic / Gemini / Ollama     │
│  - Retry Logic & Rate Limiting              │
│  - Cost Tracking                            │
└─────────────┬───────────────────────────────┘
              │
┌─────────────▼───────────────────────────────┐
│  Multi-Cloud Storage Layer                  │
│  - S3 / R2 / Azure / GCS / MinIO            │
│  - Local Filesystem                         │
└─────────────┬───────────────────────────────┘
              │
┌─────────────▼───────────────────────────────┐
│        Output (PDF Documents)               │
└─────────────────────────────────────────────┘
```

## Key Components

### 1. Configuration System (config.py)
- **Pydantic-based** configuration management
- Hierarchical settings: LLM, Storage, Pipeline, PDF, Content
- Environment variable support
- Type-safe and validated

### 2. Data Models (models.py)
- **Enums**: Grade, Topic, PDFType, DifficultyLevel, etc.
- **Dataclasses**: JobDefinition, PipelineState, GeneratedContent, etc.
- Structured data validation and serialization
- State tracking throughout pipeline

### 3. Base Agent Architecture (agents/base_agent.py)
- Abstract base class for all agents
- Built-in retry logic using Tenacity
- Structured logging integration
- Result tracking with AgentResult
- LLM call management

### 4. Specialized Agents
- **CSVIntakeAgent**: Validates and normalizes input records
- **CurriculumAgent**: Provides grade-specific educational standards
- Additional agents follow same pattern

### 5. LLM Provider Factory (llm_provider.py)
- Multi-LLM support (OpenAI, Anthropic, Gemini, Ollama)
- Automatic provider selection
- Fallback mechanisms
- Lazy initialization

### 6. Storage Backend (storage.py)
- Multi-cloud support (S3, R2, Azure, GCS, MinIO)
- Local filesystem fallback
- Unified interface for all backends
- Factory pattern for easy extension

### 7. Orchestration (orchestrator.py)
- LangGraph-based workflow management
- Agent registration and coordination
- Conditional routing for dynamic workflows
- State management across agents

### 8. Logging System (logging_config.py)
- Structured JSON logging
- Context-aware logging
- Integration with LangGraph tracing
- Observability ready

## Data Flow

1. **Input**: CSV file with educational content specifications
2. **CSV Intake**: Validates schema, normalizes grades, infers defaults
3. **Curriculum**: Fetches grade-specific guidelines
4. **Content Generation**: Creates age-appropriate content
5. **Variant Generation**: Generates unique variants
6. **Handwriting Intelligence**: Determines layout requirements
7. **Layout**: Optimizes page composition
8. **Design**: Applies theming and visual assets
9. **PDF Rendering**: Generates print-ready PDFs
10. **QA**: Validates quality metrics
11. **Metadata**: Generates marketplace metadata
12. **Storage**: Uploads to configured backend
13. **Catalog**: Indexes in searchable catalog

## State Management

The **PipelineState** dataclass tracks:
- Job metadata (job_id, stages, timestamps)
- Current processing stage
- Results from each agent
- Accumulated errors and warnings
- Complete audit trail

## Error Handling

- **Agent-level**: Try-catch with structured logging
- **Retry logic**: Exponential backoff via Tenacity
- **State tracking**: All errors accumulated in state
- **Graceful degradation**: Pipeline continues with warnings

## Extension Points

To add new agents:
1. Extend BaseAgent class
2. Implement async execute() method
3. Use structured logging
4. Register with orchestrator
5. Add edges in workflow graph

## Future Enhancements

- Caching layer for curriculum data
- Distributed processing with Temporal
- Advanced observability with OpenTelemetry
- Content quality benchmarking
- A/B testing framework
- Cost optimization
- Auto-scaling for variable load
