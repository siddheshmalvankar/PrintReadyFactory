"""Layout Agent - creates print-ready page layout specifications"""

from src.agents.base_agent import BaseAgent, AgentResult
from src.config import get_settings
from src.models import ContentLength, LayoutSpec, PDFType, PipelineState


class LayoutAgent(BaseAgent):
    """Determines margins, line spacing, and printable content area."""

    def __init__(self):
        super().__init__("layout-agent")

    async def execute(self, state: PipelineState) -> AgentResult:
        """Create a layout spec for A4/Letter PDF generation."""
        try:
            if not state.job_definition:
                return AgentResult(False, "Missing job definition", error="job_definition not provided")

            settings = get_settings()
            page_width = 8.27 if settings.pdf.page_size == "A4" else 8.5
            page_height = 11.69 if settings.pdf.page_size == "A4" else 11.0
            margins = settings.pdf
            content_width = page_width - margins.margin_left - margins.margin_right
            content_height = page_height - margins.margin_top - margins.margin_bottom

            lines_per_page = {
                ContentLength.SHORT: 18,
                ContentLength.MEDIUM: 24,
                ContentLength.LONG: 30,
            }.get(state.job_definition.content_length, 24)

            handwriting_lines = 0
            if state.handwriting_spec and state.handwriting_spec.enabled:
                handwriting_lines = state.handwriting_spec.practice_lines
                lines_per_page = max(lines_per_page, handwriting_lines)

            layout = LayoutSpec(
                page_count=1,
                lines_per_page=lines_per_page,
                line_height=content_height / max(lines_per_page, 1),
                margin_top=margins.margin_top,
                margin_bottom=margins.margin_bottom,
                margin_left=margins.margin_left,
                margin_right=margins.margin_right,
                content_width=content_width,
                content_height=content_height,
                page_size=settings.pdf.page_size,
                include_answer_key=state.job_definition.pdf_type == PDFType.READING_COMPREHENSION,
                handwriting_line_count=handwriting_lines,
            )

            self._log_execution("layout_spec_created", page_size=layout.page_size)
            return AgentResult(True, "Layout spec created", data=layout)
        except Exception as e:
            self._log_error("layout_spec_failed", error=str(e))
            return AgentResult(False, "Layout spec failed", error=str(e))
