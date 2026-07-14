"""PDF Agent - renders print-ready worksheet PDFs"""

import hashlib
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Flowable, Paragraph, SimpleDocTemplate, Spacer

from src.agents.base_agent import BaseAgent, AgentResult
from src.config import get_settings
from src.models import FontSize, PDFDocument, PipelineState, Topic


class SketchFlowable(Flowable):
    """Theme-aware black-and-white sketch rendered directly into the PDF."""

    def __init__(self, theme: str, width: float, height: float, accent: str, seed: str = ""):
        super().__init__()
        self.theme = theme
        self.width = width
        self.height = height
        self.accent = accent
        digest = hashlib.sha256(seed.encode("utf-8")).hexdigest() if seed else "0"
        self.variant_index = int(digest[:8], 16) % 4

    def wrap(self, available_width, available_height):
        self.width = min(self.width, available_width)
        self.height = min(self.height, available_height)
        return self.width, self.height

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#111827"))
        canvas.setFillColor(colors.white)
        canvas.setLineWidth(1.5)
        canvas.rect(0, 0, self.width, self.height, stroke=1, fill=0)
        canvas.setStrokeColor(colors.HexColor(self.accent))
        canvas.setLineWidth(1)
        canvas.rect(8, 8, self.width - 16, self.height - 16, stroke=1, fill=0)
        canvas.setStrokeColor(colors.HexColor("#111827"))
        canvas.setFillColor(colors.white)

        draw_fn = {
            "space": self._draw_space,
            "animals": self._draw_animals,
            "nature": self._draw_nature,
            "ocean": self._draw_ocean,
            "princess": self._draw_princess,
            "dinosaur": self._draw_dinosaur,
            "robotics": self._draw_robotics,
            "science-lab": self._draw_science_lab,
            "neutral": self._draw_neutral,
        }.get(self.theme, self._draw_neutral)
        draw_fn(canvas)
        self._draw_trace_prompts(canvas)
        canvas.restoreState()

    def _label(self, canvas, text, x, y):
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#111827"))
        canvas.drawCentredString(x, y, text)
        canvas.setFillColor(colors.white)

    def _draw_space(self, canvas):
        w, h = self.width, self.height
        canvas.circle(w * 0.32, h * 0.58, h * 0.14, stroke=1, fill=0)
        canvas.ellipse(w * 0.18, h * 0.52, w * 0.46, h * 0.64, stroke=1, fill=0)
        canvas.circle(w * 0.68, h * 0.64, h * 0.08, stroke=1, fill=0)
        for x, y in [(0.18, 0.78), (0.55, 0.82), (0.78, 0.42), (0.42, 0.32)]:
            self._star(canvas, w * x, h * y, 9)
        self._label(canvas, "planet", w * 0.32, h * 0.38)
        self._label(canvas, "moon", w * 0.68, h * 0.52)

    def _draw_animals(self, canvas):
        w, h = self.width, self.height
        canvas.ellipse(w * 0.24, h * 0.38, w * 0.68, h * 0.66, stroke=1, fill=0)
        canvas.circle(w * 0.72, h * 0.58, h * 0.08, stroke=1, fill=0)
        canvas.line(w * 0.30, h * 0.38, w * 0.25, h * 0.22)
        canvas.line(w * 0.58, h * 0.38, w * 0.58, h * 0.22)
        canvas.line(w * 0.78, h * 0.58, w * 0.88, h * 0.66)
        canvas.circle(w * 0.75, h * 0.60, 2, stroke=1, fill=1)
        self._label(canvas, "body", w * 0.46, h * 0.32)
        self._label(canvas, "habitat", w * 0.50, h * 0.12)

    def _draw_nature(self, canvas):
        w, h = self.width, self.height
        canvas.line(w * 0.15, h * 0.22, w * 0.85, h * 0.22)
        canvas.rect(w * 0.45, h * 0.22, w * 0.08, h * 0.30, stroke=1, fill=0)
        canvas.circle(w * 0.49, h * 0.62, h * 0.12, stroke=1, fill=0)
        canvas.circle(w * 0.40, h * 0.56, h * 0.10, stroke=1, fill=0)
        canvas.circle(w * 0.58, h * 0.56, h * 0.10, stroke=1, fill=0)
        canvas.bezier(w * 0.20, h * 0.22, w * 0.28, h * 0.34, w * 0.34, h * 0.10, w * 0.42, h * 0.22)
        self._label(canvas, "roots", w * 0.36, h * 0.12)
        self._label(canvas, "leaves", w * 0.62, h * 0.72)

    def _draw_ocean(self, canvas):
        w, h = self.width, self.height
        for idx in range(3):
            y = h * (0.22 + idx * 0.12)
            canvas.bezier(w * 0.12, y, w * 0.25, y + 18, w * 0.38, y - 18, w * 0.52, y)
            canvas.bezier(w * 0.52, y, w * 0.65, y + 18, w * 0.78, y - 18, w * 0.90, y)
        canvas.ellipse(w * 0.35, h * 0.55, w * 0.68, h * 0.72, stroke=1, fill=0)
        canvas.line(w * 0.35, h * 0.64, w * 0.25, h * 0.72)
        canvas.line(w * 0.35, h * 0.64, w * 0.25, h * 0.56)
        canvas.circle(w * 0.62, h * 0.65, 2, stroke=1, fill=1)
        self._label(canvas, "waves", w * 0.50, h * 0.12)
        self._label(canvas, "fish", w * 0.52, h * 0.76)

    def _draw_princess(self, canvas):
        w, h = self.width, self.height
        canvas.rect(w * 0.28, h * 0.22, w * 0.44, h * 0.36, stroke=1, fill=0)
        for x in [0.28, 0.42, 0.58, 0.72]:
            canvas.rect(w * x - 8, h * 0.58, 16, h * 0.12, stroke=1, fill=0)
        canvas.line(w * 0.28, h * 0.70, w * 0.50, h * 0.86)
        canvas.line(w * 0.50, h * 0.86, w * 0.72, h * 0.70)
        canvas.rect(w * 0.46, h * 0.22, w * 0.08, h * 0.18, stroke=1, fill=0)
        self._label(canvas, "tower", w * 0.28, h * 0.74)
        self._label(canvas, "gate", w * 0.50, h * 0.14)

    def _draw_dinosaur(self, canvas):
        w, h = self.width, self.height
        canvas.ellipse(w * 0.22, h * 0.34, w * 0.66, h * 0.58, stroke=1, fill=0)
        canvas.circle(w * 0.72, h * 0.55, h * 0.07, stroke=1, fill=0)
        canvas.line(w * 0.25, h * 0.46, w * 0.10, h * 0.55)
        canvas.line(w * 0.36, h * 0.34, w * 0.32, h * 0.20)
        canvas.line(w * 0.56, h * 0.34, w * 0.60, h * 0.20)
        for x in [0.34, 0.44, 0.54]:
            canvas.line(w * x, h * 0.58, w * (x + 0.04), h * 0.70)
            canvas.line(w * (x + 0.04), h * 0.70, w * (x + 0.08), h * 0.58)
        self._label(canvas, "tail", w * 0.14, h * 0.60)
        self._label(canvas, "fossil clues", w * 0.52, h * 0.12)

    def _draw_robotics(self, canvas):
        w, h = self.width, self.height
        canvas.rect(w * 0.34, h * 0.34, w * 0.32, h * 0.28, stroke=1, fill=0)
        canvas.rect(w * 0.40, h * 0.66, w * 0.20, h * 0.16, stroke=1, fill=0)
        canvas.circle(w * 0.45, h * 0.74, 3, stroke=1, fill=1)
        canvas.circle(w * 0.55, h * 0.74, 3, stroke=1, fill=1)
        canvas.line(w * 0.34, h * 0.52, w * 0.22, h * 0.64)
        canvas.line(w * 0.66, h * 0.52, w * 0.78, h * 0.64)
        canvas.line(w * 0.42, h * 0.34, w * 0.38, h * 0.18)
        canvas.line(w * 0.58, h * 0.34, w * 0.62, h * 0.18)
        self._label(canvas, "sensor", w * 0.50, h * 0.86)
        self._label(canvas, "code steps", w * 0.50, h * 0.12)

    def _draw_science_lab(self, canvas):
        w, h = self.width, self.height
        canvas.line(w * 0.20, h * 0.22, w * 0.80, h * 0.22)
        canvas.rect(w * 0.32, h * 0.22, w * 0.12, h * 0.42, stroke=1, fill=0)
        canvas.ellipse(w * 0.30, h * 0.60, w * 0.46, h * 0.68, stroke=1, fill=0)
        canvas.line(w * 0.56, h * 0.68, w * 0.68, h * 0.26)
        canvas.line(w * 0.62, h * 0.68, w * 0.74, h * 0.26)
        canvas.ellipse(w * 0.64, h * 0.20, w * 0.78, h * 0.30, stroke=1, fill=0)
        self._label(canvas, "observe", w * 0.38, h * 0.72)
        self._label(canvas, "record", w * 0.70, h * 0.12)

    def _draw_neutral(self, canvas):
        w, h = self.width, self.height
        canvas.rect(w * 0.24, h * 0.24, w * 0.52, h * 0.38, stroke=1, fill=0)
        canvas.line(w * 0.30, h * 0.54, w * 0.70, h * 0.54)
        canvas.line(w * 0.30, h * 0.46, w * 0.62, h * 0.46)
        canvas.line(w * 0.30, h * 0.38, w * 0.68, h * 0.38)
        canvas.circle(w * 0.20, h * 0.72, h * 0.07, stroke=1, fill=0)
        self._label(canvas, "main idea", w * 0.50, h * 0.66)
        self._label(canvas, "details", w * 0.50, h * 0.16)

    def _star(self, canvas, x, y, size):
        canvas.line(x - size, y, x + size, y)
        canvas.line(x, y - size, x, y + size)
        canvas.line(x - size * 0.6, y - size * 0.6, x + size * 0.6, y + size * 0.6)
        canvas.line(x - size * 0.6, y + size * 0.6, x + size * 0.6, y - size * 0.6)

    def _draw_trace_prompts(self, canvas):
        w, h = self.width, self.height
        placements = [
            [(0.12, 0.88, "label 1"), (0.78, 0.18, "detail")],
            [(0.72, 0.86, "label 1"), (0.16, 0.18, "evidence")],
            [(0.14, 0.16, "main idea"), (0.72, 0.78, "label 2")],
            [(0.40, 0.88, "title word"), (0.40, 0.14, "caption")],
        ]
        canvas.setStrokeColor(colors.HexColor("#6b7280"))
        canvas.setDash(3, 3)
        for x_factor, y_factor, label in placements[self.variant_index]:
            x = w * x_factor
            y = h * y_factor
            canvas.roundRect(x, y, 68, 18, 4, stroke=1, fill=0)
            canvas.setDash()
            self._label(canvas, label, x + 34, y + 5)
            canvas.setDash(3, 3)
        canvas.setDash()


class PDFAgent(BaseAgent):
    """Converts generated content variants into final printable PDF files."""

    def __init__(self):
        super().__init__("pdf-agent")

    async def execute(self, state: PipelineState) -> AgentResult:
        """Render one PDF per generated content variant."""
        try:
            if not state.job_definition:
                return AgentResult(False, "Missing job definition", error="job_definition not provided")

            contents = []
            if state.variants and state.variants.content_items:
                contents = state.variants.content_items
            elif state.generated_content:
                contents = [state.generated_content]

            if not contents:
                return AgentResult(False, "No generated content", error="No content available for PDF rendering")

            settings = get_settings()
            output_dir = Path(settings.storage.local_path)
            output_dir.mkdir(parents=True, exist_ok=True)

            documents = []
            for sequence, content in enumerate(contents, 1):
                file_path = self._build_file_path(output_dir, state, content.variant_number, sequence)
                self._render_pdf(file_path, state, content)
                documents.append(
                    PDFDocument(
                        job_id=state.job_id,
                        file_path=str(file_path),
                        file_size=file_path.stat().st_size,
                        page_count=max(1, state.layout_spec.page_count if state.layout_spec else 1),
                        metadata={
                            "variant_number": content.variant_number,
                            "content_id": content.content_id,
                            "pdf_type": state.job_definition.pdf_type.value,
                        },
                    )
                )

            self._log_execution("pdfs_rendered", count=len(documents))
            return AgentResult(True, f"Rendered {len(documents)} PDF files", data=documents)
        except Exception as e:
            self._log_error("pdf_rendering_failed", error=str(e))
            return AgentResult(False, "PDF rendering failed", error=str(e))

    def _build_file_path(self, output_dir: Path, state: PipelineState, variant_number: int, sequence: int) -> Path:
        job = state.job_definition
        filename = (
            f"{sequence:03d}_"
            f"{self._safe_filename(job.grade.value)}_"
            f"{self._safe_filename(job.topic.value)}_"
            f"variant-{variant_number}_"
            f"{job.job_id[:8]}.pdf"
        )
        file_path = output_dir / filename
        if file_path.exists():
            file_path = output_dir / filename.replace(".pdf", f"_{sequence}.pdf")
        return file_path

    def _render_pdf(self, file_path: Path, state: PipelineState, content):
        job = state.job_definition
        layout = state.layout_spec
        design = state.design_assets
        page_size_name = layout.page_size if layout else get_settings().pdf.page_size
        page_size = letter if page_size_name.lower() == "letter" else A4
        margins = layout or get_settings().pdf
        body_size = self._font_size_points(job.font_size)
        accent = design.accent_color if design else "#2563eb"

        doc = SimpleDocTemplate(
            str(file_path),
            pagesize=page_size,
            rightMargin=margins.margin_right * inch,
            leftMargin=margins.margin_left * inch,
            topMargin=margins.margin_top * inch,
            bottomMargin=margins.margin_bottom * inch,
            title=f"{job.topic.value} {job.grade.value}",
            author="PrintReady AI Factory",
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "WorksheetTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            fontSize=20,
            leading=24,
            textColor=colors.HexColor(accent),
            spaceAfter=10,
        )
        meta_style = ParagraphStyle(
            "WorksheetMeta",
            parent=styles["Normal"],
            alignment=TA_CENTER,
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#4b5563"),
            spaceAfter=14,
        )
        body_style = ParagraphStyle(
            "WorksheetBody",
            parent=styles["BodyText"],
            fontSize=body_size,
            leading=body_size + 5,
            textColor=colors.HexColor("#111827"),
            spaceAfter=9,
        )

        story = [Paragraph(job.topic.value.replace("-", " ").title(), title_style)]

        if job.topic == Topic.SKETCH:
            sketch_width = page_size[0] - doc.leftMargin - doc.rightMargin
            sketch_height = min(6.7 * inch, page_size[1] - doc.topMargin - doc.bottomMargin - 1.1 * inch)
            story.append(Spacer(1, 0.15 * inch))
            seed = f"{state.job_id}:{content.content_id}:{content.variant_number}"
            story.append(SketchFlowable(job.theme.value, sketch_width, sketch_height, accent, seed=seed))
        else:
            for block in content.content_text.split("\n"):
                text = block.strip()
                if not text:
                    story.append(Spacer(1, 0.12 * inch))
                    continue
                story.append(Paragraph(self._escape(text), body_style))

        if state.handwriting_spec and state.handwriting_spec.enabled:
            story.append(Spacer(1, 0.18 * inch))
            story.append(Paragraph("Practice Lines", meta_style))
            for _ in range(state.handwriting_spec.practice_lines):
                story.append(Spacer(1, state.handwriting_spec.line_spacing * inch))

        doc.build(
            story,
            onFirstPage=lambda canvas, document: self._draw_page_frame(canvas, document, state),
            onLaterPages=lambda canvas, document: self._draw_page_frame(canvas, document, state),
        )

    def _draw_page_frame(self, canvas, document, state: PipelineState):
        design = state.design_assets
        accent = design.accent_color if design else "#2563eb"
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor(accent))
        canvas.setLineWidth(1.2)
        frame_left = document.leftMargin * 0.65
        frame_bottom = document.bottomMargin * 0.85
        frame_width = document.pagesize[0] - document.leftMargin * 1.3
        frame_height = document.pagesize[1] - document.topMargin * 0.65 - frame_bottom
        canvas.roundRect(
            frame_left,
            frame_bottom,
            frame_width,
            frame_height,
            10,
            stroke=1,
            fill=0,
        )
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#6b7280"))
        footer = f"PrintReady Factory | {state.job_id[:8]}"
        footer_y = max(0.18 * inch, document.bottomMargin * 0.38)
        canvas.drawRightString(document.pagesize[0] - document.rightMargin, footer_y, footer)

        if state.handwriting_spec and state.handwriting_spec.enabled:
            self._draw_handwriting_rules(canvas, document, state)

        canvas.restoreState()

    def _draw_handwriting_rules(self, canvas, document, state: PipelineState):
        spec = state.handwriting_spec
        if not spec:
            return
        width = document.pagesize[0] - document.leftMargin - document.rightMargin
        x = document.leftMargin
        y = document.bottomMargin + 0.45 * inch
        canvas.setStrokeColor(colors.HexColor("#9ca3af"))
        for _ in range(spec.practice_lines):
            canvas.line(x, y, x + width, y)
            if spec.show_midline:
                canvas.setDash(2, 3)
                canvas.line(x, y + (spec.line_spacing * inch / 2), x + width, y + (spec.line_spacing * inch / 2))
                canvas.setDash()
            y += spec.line_spacing * inch

    @staticmethod
    def _font_size_points(font_size: FontSize) -> int:
        return {FontSize.SMALL: 11, FontSize.MEDIUM: 13, FontSize.LARGE: 16}.get(font_size, 13)

    @staticmethod
    def _escape(text: str) -> str:
        return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    @staticmethod
    def _safe_filename(value: str) -> str:
        return re.sub(r"[^a-zA-Z0-9._-]+", "-", value.strip().lower()).strip("-") or "item"
