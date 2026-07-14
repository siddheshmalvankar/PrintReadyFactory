"""Design Agent - selects printable visual treatment"""

from src.agents.base_agent import BaseAgent, AgentResult
from src.models import DesignAssets, Theme, PipelineState


class DesignAgent(BaseAgent):
    """Creates restrained, school-friendly visual assets for worksheets."""

    THEME_COLORS = {
        Theme.SPACE: {"accent": "#4f46e5", "soft": "#eef2ff"},
        Theme.ANIMALS: {"accent": "#16a34a", "soft": "#f0fdf4"},
        Theme.NATURE: {"accent": "#15803d", "soft": "#f7fee7"},
        Theme.OCEAN: {"accent": "#0284c7", "soft": "#ecfeff"},
        Theme.PRINCESS: {"accent": "#db2777", "soft": "#fdf2f8"},
        Theme.DINOSAUR: {"accent": "#65a30d", "soft": "#f7fee7"},
        Theme.ROBOTICS: {"accent": "#475569", "soft": "#f8fafc"},
        Theme.SCIENCE_LAB: {"accent": "#0891b2", "soft": "#ecfeff"},
        Theme.NEUTRAL: {"accent": "#2563eb", "soft": "#f8fafc"},
    }

    def __init__(self):
        super().__init__("design-agent")

    async def execute(self, state: PipelineState) -> AgentResult:
        """Create printable design assets from job theme."""
        try:
            if not state.job_definition:
                return AgentResult(False, "Missing job definition", error="job_definition not provided")

            palette = self.THEME_COLORS.get(state.job_definition.theme, self.THEME_COLORS[Theme.NEUTRAL])
            design = DesignAssets(
                theme=state.job_definition.theme,
                border_style="thin-rounded",
                header_style="marketplace-worksheet",
                footer_style="page-number-and-job-id",
                icon_set=state.job_definition.theme.value,
                color_scheme={
                    "accent": palette["accent"],
                    "soft": palette["soft"],
                    "text": "#111827",
                    "muted": "#6b7280",
                    "rule": "#d1d5db",
                },
                accent_color=palette["accent"],
                background_color="#ffffff",
            )

            self._log_execution("design_assets_created", theme=design.theme.value)
            return AgentResult(True, "Design assets created", data=design)
        except Exception as e:
            self._log_error("design_assets_failed", error=str(e))
            return AgentResult(False, "Design assets failed", error=str(e))
