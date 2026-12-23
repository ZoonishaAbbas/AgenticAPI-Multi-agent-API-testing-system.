from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.database.models import APIProject
from app.schemas.project import ProjectCreate, ProjectResponse

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("/", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    project_data: ProjectCreate,
    db: AsyncSession = Depends(get_db)
):
    project = APIProject(
        name=project_data.name,
        base_url=str(project_data.base_url),
        openapi_spec=project_data.openapi_spec
    )

    db.add(project)
    await db.commit()
    await db.refresh(project)

    return project


@router.get("/", response_model=list[ProjectResponse])
async def get_projects(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(APIProject).order_by(APIProject.id.desc())
    )
    return result.scalars().all()


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(APIProject).where(APIProject.id == project_id)
    )
    project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return project

from pydantic import BaseModel


class ProjectUpdate(BaseModel):
    openapi_spec: dict


@router.put("/{project_id}")
async def update_project(
    project_id: int,
    project_data: ProjectUpdate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(APIProject).where(APIProject.id == project_id)
    )

    project = result.scalar_one_or_none()

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    project.openapi_spec = project_data.openapi_spec

    await db.commit()
    await db.refresh(project)

    return {
        "message": "Project updated successfully",
        "project_id": project.id,
        "openapi_spec": project.openapi_spec
    }
