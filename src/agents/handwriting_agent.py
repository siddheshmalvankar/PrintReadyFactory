"""Handwriting Agent - prepares handwriting and tracing worksheet rules"""

from src.agents.base_agent import BaseAgent, AgentResult
from src.models import HandwritingSpec, PDFType, PipelineState


class HandwritingAgent(BaseAgent):
    """Configures handwriting-specific printable behavior."""

    def __init__(self):
        super().__init__("handwriting-agent")

    async def execute(self, state: PipelineState) -> AgentResult:
        """Create handwriting guidance for the downstream layout and PDF stages."""
        try:
            if not state.job_definition:
                return AgentResult(False, "Missing job definition", error="job_definition not provided")

            pdf_type = state.job_definition.pdf_type
            enabled = pdf_type in {
                PDFType.CURSIVE_HANDWRITING,
                PDFType.NORMAL_TRACING,
                PDFType.PRACTICE_WRITING,
            }
            trace_text = pdf_type in {PDFType.CURSIVE_HANDWRITING, PDFType.NORMAL_TRACING}
            line_style = "cursive" if pdf_type == PDFType.CURSIVE_HANDWRITING else "primary"

            spec = HandwritingSpec(
                enabled=enabled,
                line_style=line_style,
                line_spacing=0.42 if enabled else 0.0,
                show_baseline=enabled,
                show_midline=enabled and state.job_definition.grade.value in {"pre-k", "kg", "grade-1", "grade-2"},
                trace_text=trace_text,
                practice_lines=10 if enabled else 0,
            )

            self._log_execution("handwriting_spec_created", enabled=enabled, line_style=line_style)
            return AgentResult(True, "Handwriting spec created", data=spec)
        except Exception as e:
            self._log_error("handwriting_spec_failed", error=str(e))
            return AgentResult(False, "Handwriting spec failed", error=str(e))
