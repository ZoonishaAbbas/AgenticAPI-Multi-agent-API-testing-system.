from typing import TypedDict, Any


class TestingState(TypedDict, total=False):
    project_id: int
    base_url: str
    openapi_spec: dict[str, Any]

    discovery_result: dict[str, Any]
    planning_result: dict[str, Any]
    generation_result: dict[str, Any]

    execution_results: list[dict[str, Any]]
    analysis_result: dict[str, Any]

    current_agent: str
    errors: list[str]