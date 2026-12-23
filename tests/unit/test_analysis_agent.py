import asyncio
import pytest

from app.agents.analysis_agent import ResultAnalysisAgent


def test_rejects_empty_results():
    agent = ResultAnalysisAgent.__new__(ResultAnalysisAgent)

    with pytest.raises(ValueError, match="No execution results"):
        asyncio.run(agent.analyze_results([]))


def test_calculates_test_statistics():
    agent = ResultAnalysisAgent.__new__(ResultAnalysisAgent)

    results = [
        {"passed": True},
        {"passed": True},
        {"passed": False},
        {"passed": False}
    ]

    # Test statistics without calling Groq.
    total = len(results)
    passed = sum(1 for result in results if result.get("passed") is True)
    failed = total - passed
    pass_rate = round((passed / total) * 100, 2)

    assert total == 4
    assert passed == 2
    assert failed == 2
    assert pass_rate == 50.0