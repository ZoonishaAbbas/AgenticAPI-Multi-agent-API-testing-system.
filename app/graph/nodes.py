
from app.graph.state import TestingState

from app.agents.discovery_agent import APIDiscoveryAgent
from app.agents.planning_agent import TestPlanningAgent
from app.agents.generation_agent import TestGenerationAgent
from app.agents.execution_agent import TestExecutionAgent
from app.agents.analysis_agent import ResultAnalysisAgent


async def discovery_node(state: TestingState):
    try:
        agent = APIDiscoveryAgent()
        result = await agent.analyze(state["openapi_spec"])

        return {
            "discovery_result": result,
            "current_agent": "API Discovery Agent"
        }
    except Exception as exc:
        raise RuntimeError(
            f"API Discovery Agent failed: {exc}"
        ) from exc


async def planning_node(state: TestingState):
    try:
        agent = TestPlanningAgent()
        result = await agent.create_plan(
            state["discovery_result"]
        )

        return {
            "planning_result": result,
            "current_agent": "Test Planning Agent"
        }
    except Exception as exc:
        raise RuntimeError(
            f"Test Planning Agent failed: {exc}"
        ) from exc


async def generation_node(state: TestingState):
    try:
        agent = TestGenerationAgent()
        result = await agent.generate_tests(
            state["planning_result"]
        )

        return {
            "generation_result": result,
            "current_agent": "Test Generation Agent"
        }
    except Exception as exc:
        raise RuntimeError(
            f"Test Generation Agent failed: {exc}"
        ) from exc


async def execution_node(state: TestingState):
    try:
        agent = TestExecutionAgent()
        test_cases = state["generation_result"]["test_cases"]

        results = []

        for test_case in test_cases:
            result = await agent.execute_test(
                state["base_url"],
                test_case
            )
            results.append(result)

        return {
            "execution_results": results,
            "current_agent": "Test Execution Agent"
        }
    except Exception as exc:
        raise RuntimeError(
            f"Test Execution Agent failed: {exc}"
        ) from exc


async def analysis_node(state: TestingState):
    try:
        agent = ResultAnalysisAgent()
        result = await agent.analyze_results(
            state["execution_results"]
        )

        return {
            "analysis_result": result,
            "current_agent": "Result Analysis Agent"
        }
    except Exception as exc:
        raise RuntimeError(
            f"Result Analysis Agent failed: {exc}"
        ) from exc
