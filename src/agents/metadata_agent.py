"""Metadata Agent - creates marketplace-style product metadata"""

from src.agents.base_agent import BaseAgent, AgentResult
from src.models import Metadata, PipelineState


class MetadataAgent(BaseAgent):
    """Builds searchable metadata for generated educational products."""

    AGE_RANGES = {
        "pre-k": "3-5",
        "kg": "5-6",
        "grade-1": "6-7",
        "grade-2": "7-8",
        "grade-3": "8-9",
        "grade-4": "9-10",
        "grade-5": "10-11",
        "grade-6": "11-12",
        "grade-7": "12-13",
        "grade-8": "13-14",
        "grade-9": "14-15",
        "grade-10": "15-16",
    }

    def __init__(self):
        super().__init__("metadata-agent")

    async def execute(self, state: PipelineState) -> AgentResult:
        """Create metadata records for generated PDF documents."""
        try:
            if not state.job_definition:
                return AgentResult(False, "Missing job definition", error="job_definition not provided")

            job = state.job_definition
            title = f"{job.grade.value.title()} {job.topic.value.replace('-', ' ').title()} {job.pdf_type.value.replace('-', ' ').title()}"
            keywords = list(dict.fromkeys(job.keywords + [job.grade.value, job.topic.value, job.pdf_type.value, job.theme.value]))
            tags = [job.grade.value, job.topic.value, job.pdf_type.value, job.difficulty_level.value, job.theme.value]
            page_count = sum(doc.page_count for doc in state.pdf_documents) or 1
            readability = self._readability_score(state)

            metadata = Metadata(
                title=title,
                description=(
                    f"Printable {job.pdf_type.value.replace('-', ' ')} for {job.grade.value} students "
                    f"focused on {job.topic.value.replace('-', ' ')}. Includes grade-aware content, "
                    "clean worksheet layout, and classroom-ready PDF formatting."
                ),
                keywords=keywords,
                tags=tags,
                category="education-printables",
                grade=job.grade,
                topic=job.topic,
                theme=job.theme,
                language=job.language,
                page_count=page_count,
                difficulty_level=job.difficulty_level,
                readability_score=readability,
                estimated_age_range=self.AGE_RANGES.get(job.grade.value, "8-12"),
            )

            self._log_execution("metadata_created", title=title)
            return AgentResult(True, "Metadata created", data=[metadata])
        except Exception as e:
            self._log_error("metadata_failed", error=str(e))
            return AgentResult(False, "Metadata failed", error=str(e))

    def _readability_score(self, state: PipelineState) -> float:
        texts = []
        if state.variants:
            texts = [item.content_text for item in state.variants.content_items]
        elif state.generated_content:
            texts = [state.generated_content.content_text]
        words = " ".join(texts).split()
        if not words:
            return 0.0
        avg_word_length = sum(len(word.strip(".,!?;:")) for word in words) / len(words)
        return round(max(0.0, min(100.0, 110 - (avg_word_length * 10))), 2)
