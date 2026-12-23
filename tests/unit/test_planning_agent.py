import pytest

from app.agents.planning_agent import TestPlanningAgent


def test_planning_agent_rejects_empty_endpoints():
    agent = TestPlanningAgent.__new__(TestPlanningAgent)

    with pytest.raises(ValueError, match="No discovered endpoints"):
        import asyncio
        asyncio.run(agent.create_plan({"endpoints": []}))


def test_planning_agent_rejects_missing_endpoints():
    agent = TestPlanningAgent.__new__(TestPlanningAgent)

    with pytest.raises(ValueError, match="No discovered endpoints"):
        import asyncio
        asyncio.run(agent.create_plan({}))