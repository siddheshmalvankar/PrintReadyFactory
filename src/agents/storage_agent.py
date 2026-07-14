"""Storage Agent - records generated PDF storage locations"""

from pathlib import Path

from src.agents.base_agent import BaseAgent, AgentResult
from src.models import PipelineState


class StorageAgent(BaseAgent):
    """Finalizes local storage paths for generated PDF documents."""

    def __init__(self):
        super().__init__("storage-agent")

    async def execute(self, state: PipelineState) -> AgentResult:
        """Validate stored PDF paths and return storage references."""
        try:
            if not state.pdf_documents:
                return AgentResult(False, "No PDFs to store", error="pdf_documents is empty")

            paths = []
            for document in state.pdf_documents:
                path = Path(document.file_path)
                if not path.exists():
                    return AgentResult(False, "Stored PDF missing", error=f"Missing file: {path}")
                paths.append(str(path.absolute()))

            self._log_execution("storage_paths_recorded", count=len(paths))
            return AgentResult(True, "Storage paths recorded", data=paths)
        except Exception as e:
            self._log_error("storage_failed", error=str(e))
            return AgentResult(False, "Storage failed", error=str(e))
