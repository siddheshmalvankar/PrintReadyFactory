"""LangGraph-based workflow orchestration"""

from typing import Any, Callable
from langgraph.graph import StateGraph
from src.models import PipelineState


class PrintReadyOrchestrator:
    """Orchestrates multi-agent workflow using LangGraph"""
    
    def __init__(self):
        self.graph = StateGraph(PipelineState)
        self.agents: dict[str, Callable] = {}
    
    def register_agent(self, agent_name: str, agent_fn: Callable):
        """Register an agent function"""
        self.agents[agent_name] = agent_fn
        self.graph.add_node(agent_name, agent_fn)
    
    def add_edge(self, source: str, target: str):
        """Add edge between agents"""
        self.graph.add_edge(source, target)
    
    def add_conditional_edge(
        self,
        source: str,
        condition_fn: Callable[[PipelineState], str],
        edge_map: dict[str, str],
    ):
        """Add conditional edge for dynamic routing"""
        self.graph.add_conditional_edges(source, condition_fn, edge_map)
    
    def set_entry_point(self, agent_name: str):
        """Set the starting node"""
        self.graph.set_entry_point(agent_name)
    
    def set_finish_point(self, agent_name: str):
        """Set the terminal node"""
        self.graph.set_finish_point(agent_name)
    
    def build(self):
        """Build the workflow graph"""
        return self.graph.compile()
