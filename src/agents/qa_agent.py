"""QA Agent - validates generated print artifacts"""

from pathlib import Path

from src.agents.base_agent import BaseAgent, AgentResult
from src.models import PipelineState


class QAAgent(BaseAgent):
    """Performs lightweight quality gates for generated PDFs."""

    def __init__(self):
        super().__init__("qa-agent")

    async def execute(self, state: PipelineState) -> AgentResult:
        """Validate generated PDFs and attach quality results."""
        try:
            if not state.pdf_documents:
                return AgentResult(False, "No PDFs to validate", error="pdf_documents is empty")

            failures = []
            for document in state.pdf_documents:
                path = Path(document.file_path)
                checks = {
                    "exists": path.exists(),
                    "is_pdf": path.suffix.lower() == ".pdf",
                    "non_empty": path.exists() and path.stat().st_size > 1000,
                    "page_count_positive": document.page_count > 0,
                }
                document.validation_results = checks
                document.quality_score = sum(1 for passed in checks.values() if passed) / len(checks)
                if document.quality_score < 1:
                    failures.append(f"{path.name}: {checks}")

            if failures:
                return AgentResult(False, "PDF QA failed", error="; ".join(failures), data=state.pdf_documents)

            self._log_execution("pdf_qa_passed", count=len(state.pdf_documents))
            return AgentResult(True, "PDF QA passed", data=state.pdf_documents)
        except Exception as e:
            self._log_error("pdf_qa_failed", error=str(e))
            return AgentResult(False, "PDF QA failed", error=str(e))
