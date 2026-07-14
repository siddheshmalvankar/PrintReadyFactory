"""Catalog Agent - registers generated products in a local catalog index"""

from src.agents.base_agent import BaseAgent, AgentResult
from src.models import CatalogEntry, PipelineState


class CatalogAgent(BaseAgent):
    """Creates catalog entries for downstream search or marketplace export."""

    def __init__(self):
        super().__init__("catalog-agent")

    async def execute(self, state: PipelineState) -> AgentResult:
        """Create catalog entries for each stored PDF."""
        try:
            if not state.pdf_documents:
                return AgentResult(False, "No PDFs to catalog", error="pdf_documents is empty")
            if not state.metadata_items and not state.metadata:
                return AgentResult(False, "No metadata to catalog", error="metadata is missing")

            metadata = state.metadata_items[0] if state.metadata_items else state.metadata
            entries = []
            for index, document in enumerate(state.pdf_documents):
                storage_path = state.storage_paths[index] if index < len(state.storage_paths) else document.file_path
                entries.append(
                    CatalogEntry(
                        pdf_id=document.pdf_id,
                        metadata=metadata,
                        storage_path=storage_path,
                    )
                )

            self._log_execution("catalog_entries_created", count=len(entries))
            return AgentResult(True, "Catalog entries created", data=entries)
        except Exception as e:
            self._log_error("catalog_failed", error=str(e))
            return AgentResult(False, "Catalog failed", error=str(e))
