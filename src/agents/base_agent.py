"""Base agent class for all PrintReady agents"""

from abc import ABC, abstractmethod
from typing import Any, Optional
from dataclasses import dataclass
import inspect
from tenacity import retry, stop_after_attempt, wait_exponential
from src.models import PipelineState
from src.logging_config import get_logger


@dataclass
class AgentResult:
    """Agent execution result"""
    success: bool
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None


class BaseAgent(ABC):
    """Base class for all agents"""
    
    def __init__(self, name: str, llm_provider: Any = None):
        self.name = name
        self.llm = llm_provider
        self.logger = get_logger(self.name)
    
    @abstractmethod
    async def execute(self, state: PipelineState) -> AgentResult:
        """Execute agent logic. Must be implemented by subclasses."""
        pass
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def _call_llm(self, prompt: str, **kwargs) -> str:
        """Call LLM with retry logic"""
        if not self.llm:
            raise RuntimeError(f"LLM not initialized for {self.name}")
        
        self.logger.info("calling_llm", prompt_length=len(prompt))
        call_kwargs = {k: v for k, v in kwargs.items() if v is not None}
        if hasattr(self.llm, "ainvoke"):
            response = await self.llm.ainvoke(prompt, **call_kwargs)
        elif hasattr(self.llm, "apredict"):
            response = await self.llm.apredict(prompt, **call_kwargs)
        elif hasattr(self.llm, "invoke"):
            response = self.llm.invoke(prompt, **call_kwargs)
            if inspect.isawaitable(response):
                response = await response
        else:
            response = self.llm(prompt, **call_kwargs)
            if inspect.isawaitable(response):
                response = await response

        return self._extract_text_response(response)

    def _extract_text_response(self, response: Any) -> str:
        """Normalize provider-specific response shapes into plain text."""
        content = getattr(response, "content", response)

        if isinstance(content, str):
            return content

        if isinstance(content, list):
            text_parts = [self._extract_content_part(part) for part in content]
            return "\n".join(part for part in text_parts if part)

        if isinstance(content, dict):
            return self._extract_content_part(content)

        return str(content)

    def _extract_content_part(self, part: Any) -> str:
        """Extract text from one structured LLM content part."""
        if isinstance(part, str):
            return part

        if isinstance(part, dict):
            for key in ("text", "content", "output_text"):
                value = part.get(key)
                if isinstance(value, str):
                    return value
                if isinstance(value, list):
                    nested = [self._extract_content_part(item) for item in value]
                    return "\n".join(item for item in nested if item)
            return ""

        text = getattr(part, "text", None)
        if isinstance(text, str):
            return text

        return str(part)
    
    def _log_execution(self, message: str, **kwargs):
        """Log agent execution"""
        self.logger.info(message, agent=self.name, **kwargs)
    
    def _log_error(self, message: str, **kwargs):
        """Log agent error"""
        self.logger.error(message, agent=self.name, **kwargs)
