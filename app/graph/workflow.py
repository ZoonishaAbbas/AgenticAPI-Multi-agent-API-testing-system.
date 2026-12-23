from langgraph.graph import StateGraph, START, END

from app.graph.state import TestingState
from app.graph.nodes import (
    discovery_node,
    planning_node,
    generation_node,
    execution_node,
    analysis_node
)


def build_testing_workflow():

    graph = StateGraph(TestingState)

    graph.add_node("discovery", discovery_node)
    graph.add_node("planning", planning_node)
    graph.add_node("generation", generation_node)
    graph.add_node("execution", execution_node)
    graph.add_node("analysis", analysis_node)

    graph.add_edge(START, "discovery")
    graph.add_edge("discovery", "planning")
    graph.add_edge("planning", "generation")
    graph.add_edge("generation", "execution")
    graph.add_edge("execution", "analysis")
    graph.add_edge("analysis", END)

    return graph.compile()


testing_workflow = build_testing_workflow()