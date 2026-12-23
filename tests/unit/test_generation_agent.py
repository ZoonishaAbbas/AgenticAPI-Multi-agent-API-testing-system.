import asyncio
import pytest

from app.agents.generation_agent import TestGenerationAgent


def test_rejects_missing_test_plan():
    agent = TestGenerationAgent.__new__(TestGenerationAgent)

    with pytest.raises(ValueError, match="No test plan"):
        asyncio.run(agent.generate_tests({}))


def test_rejects_empty_test_plan():
    agent = TestGenerationAgent.__new__(TestGenerationAgent)

    with pytest.raises(ValueError, match="No test plan"):
        asyncio.run(agent.generate_tests({"test_plan": ""}))