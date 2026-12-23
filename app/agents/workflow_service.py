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

    return result