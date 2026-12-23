from app.graph.workflow import testing_workflow


def test_workflow_compiles():
    assert testing_workflow is not None


def test_workflow_has_all_nodes():
    nodes = testing_workflow.get_graph().nodes

    expected_nodes = {
        "discovery",
        "planning",
        "generation",
        "execution",
        "analysis"
    }

    assert expected_nodes.issubset(set(nodes.keys()))