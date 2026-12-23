
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.database.models import APIProject, TestRun
from app.services.workflow_service import run_testing_workflow

router = APIRouter(prefix="/test-runs", tags=["Test Runs"])


@router.post("/{project_id}")
async def start_test_run(
    project_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(APIProject).where(APIProject.id == project_id)
    )

    project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    test_run = TestRun(
        project_id=project.id,
        status="running",
        total_tests=0,
        passed_tests=0,
        failed_tests=0
    )

    db.add(test_run)
    await db.commit()
    await db.refresh(test_run)

    try:
        workflow_result = await run_testing_workflow(
            project_id=project.id,
            base_url=project.base_url,
            openapi_spec=project.openapi_spec
        )

        test_run.results = workflow_result
        test_run.total_tests = workflow_result["total_tests"]
        test_run.passed_tests = workflow_result["passed_tests"]
        test_run.failed_tests = workflow_result["failed_tests"]
        test_run.summary = workflow_result["analysis"]["analysis"]
        test_run.status = "completed"

        await db.commit()
        await db.refresh(test_run)

        return {
            "message": "Testing completed",
            "test_run_id": test_run.id,
            "project_id": project.id,
            "status": test_run.status,
            "results": workflow_result
        }

    except Exception as exc:
        test_run.status = "failed"
        test_run.summary = str(exc)[:2000]
        await db.commit()

        raise HTTPException(
            status_code=500,
            detail="Testing workflow failed"
        )


@router.get("/")
async def get_test_runs(
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(TestRun).order_by(TestRun.id.desc())
    )

    test_runs = result.scalars().all()

    return [
        {
            "id": run.id,
            "project_id": run.project_id,
            "status": run.status,
            "total_tests": run.total_tests,
            "passed_tests": run.passed_tests,
            "failed_tests": run.failed_tests,
            "unverified_tests": (
                (run.results or {}).get("unverified_tests", 0)
            ),
            "summary": run.summary,
            "created_at": run.created_at
        }
        for run in test_runs
    ]


@router.get("/{test_run_id}")
async def get_test_run(
    test_run_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(TestRun).where(TestRun.id == test_run_id)
    )

    test_run = result.scalar_one_or_none()

    if test_run is None:
        raise HTTPException(status_code=404, detail="Test run not found")

    return {
        "id": test_run.id,
        "project_id": test_run.project_id,
        "status": test_run.status,
        "total_tests": test_run.total_tests,
        "passed_tests": test_run.passed_tests,
        "failed_tests": test_run.failed_tests,
        "unverified_tests": (
            (test_run.results or {}).get("unverified_tests", 0)
        ),
        "summary": test_run.summary,
        "results": test_run.results,
        "created_at": test_run.created_at
    }
