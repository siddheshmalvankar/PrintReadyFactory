"""Tests for base agent functionality"""

import pytest
from src.agents.base_agent import BaseAgent, AgentResult
from src.models import PipelineState


class MockAgent(BaseAgent):
    """Mock agent for testing"""
    
    async def execute(self, state: PipelineState) -> AgentResult:
        return AgentResult(success=True, message="Mock execution")


@pytest.mark.asyncio
async def test_agent_creation():
    """Test agent initialization"""
    agent = MockAgent()
    assert agent.name == "mock_agent"
    assert agent.llm is None


@pytest.mark.asyncio
async def test_agent_result_creation():
    """Test AgentResult creation"""
    result = AgentResult(
        success=True,
        message="Test message",
        data={"key": "value"}
    )
    
    assert result.success is True
    assert result.message == "Test message"
    assert result.data == {"key": "value"}
