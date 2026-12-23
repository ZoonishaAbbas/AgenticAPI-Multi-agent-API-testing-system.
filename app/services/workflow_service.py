
from app.graph.workflow import testing_workflow


async def run_testing_workflow(
    project_id: int,
    base_url: str,
    openapi_spec: dict
):
    initial_state = {
        "project_id": project_id,
        "base_url": base_url,
        "openapi_spec": openapi_spec,
        "errors": []
    }

    result = await testing_workflow.ainvoke(initial_state)

    execution_results = result.get("execution_results", [])

    total_tests = len(execution_results)

    passed_tests = sum(
        1 for test in execution_results
        if test.get("status") == "PASSED"
        or test.get("passed") is True
    )

    failed_tests = sum(
        1 for test in execution_results
        if test.get("status") == "FAILED"
        or (
            test.get("status") not in {"UNVERIFIED", "PASSED"}
            and test.get("passed") is False
        )
    )

    unverified_tests = sum(
        1 for test in execution_results
        if test.get("status") == "UNVERIFIED"
    )

    return {
        "project_id": project_id,
        "discovery": result.get("discovery_result"),
        "planning": result.get("planning_result"),
        "generation": result.get("generation_result"),
        "execution_results": execution_results,
        "analysis": result.get("analysis_result"),
        "total_tests": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "unverified_tests": unverified_tests
    }
