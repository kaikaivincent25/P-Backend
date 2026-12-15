"""
Public project reads and authenticated project administration.
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.security import require_admin
from app.database import get_db
from app.models.project import (
    Project,
    ProjectImage,
    ProjectMetric,
    ProjectSection,
    ProjectStatus,
)
from app.models.skill import Skill
from app.schemas.project import ProjectCreate, ProjectDetail, ProjectListItem, ProjectUpdate

router = APIRouter(prefix="/api/projects", tags=["projects"])

PROJECT_RELATIONS = (
    selectinload(Project.stack_tags),
    selectinload(Project.images),
    selectinload(Project.metrics),
    selectinload(Project.sections),
)


async def _load_project(db: AsyncSession, project_id: int) -> Project:
    stmt = select(Project).options(*PROJECT_RELATIONS).where(Project.id == project_id)
    project = (await db.execute(stmt)).scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    return project


async def _resolve_skills(db: AsyncSession, skill_ids: list[int]) -> list[Skill]:
    if not skill_ids:
        return []
    result = await db.execute(select(Skill).where(Skill.id.in_(skill_ids)))
    skills = result.scalars().all()
    if len(skills) != len(set(skill_ids)):
        raise HTTPException(status_code=422, detail="One or more stack skill IDs do not exist.")
    return skills


def _replace_nested(project: Project, payload: ProjectUpdate) -> None:
    updates = payload.model_dump(exclude_unset=True)
    if "images" in updates:
        project.images = [ProjectImage(**image) for image in (updates.pop("images") or [])]
    if "metrics" in updates:
        project.metrics = [ProjectMetric(**metric) for metric in (updates.pop("metrics") or [])]
    if "sections" in updates:
        project.sections = [ProjectSection(**section) for section in (updates.pop("sections") or [])]

    required_fields = {"title", "slug", "summary", "description"}
    for field, value in updates.items():
        if field == "stack_skill_ids":
            continue
        if value is None and field in required_fields:
            raise HTTPException(status_code=422, detail=f"{field} cannot be null.")
        setattr(project, field, value)


@router.get("/", response_model=list[ProjectListItem])
async def list_projects(
    featured: bool | None = Query(default=None),
    stack: str | None = Query(default=None, description="Skill name to filter by"),
    status_filter: ProjectStatus | None = Query(default=None, alias="status"),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Project)
        .options(selectinload(Project.stack_tags))
        .where(Project.is_published.is_(True))
        .order_by(Project.display_order, Project.created_at.desc())
    )

    if featured is not None:
        stmt = stmt.where(Project.featured == featured)
    if status_filter is not None:
        stmt = stmt.where(Project.status == status_filter)
    if stack:
        stmt = stmt.join(Project.stack_tags).where(func.lower(Skill.name) == stack.lower())

    result = await db.execute(stmt)
    return result.unique().scalars().all()


@router.get("/admin/", response_model=list[ProjectDetail], dependencies=[Depends(require_admin)])
async def list_admin_projects(db: AsyncSession = Depends(get_db)):
    stmt = select(Project).options(*PROJECT_RELATIONS).order_by(
        Project.display_order, Project.created_at.desc()
    )
    result = await db.execute(stmt)
    return result.unique().scalars().all()


@router.post("/", response_model=ProjectDetail, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_admin)])
async def create_project(payload: ProjectCreate, db: AsyncSession = Depends(get_db)):
    data = payload.model_dump()
    skill_ids = data.pop("stack_skill_ids")
    images = data.pop("images")
    metrics = data.pop("metrics")
    sections = data.pop("sections")

    project = Project(
        **data,
        stack_tags=await _resolve_skills(db, skill_ids),
        images=[ProjectImage(**image) for image in images],
        metrics=[ProjectMetric(**metric) for metric in metrics],
        sections=[ProjectSection(**section) for section in sections],
    )
    if project.is_published and project.published_at is None:
        project.published_at = datetime.now(timezone.utc).replace(tzinfo=None)

    db.add(project)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Project slug already exists.") from exc
    await db.refresh(project, attribute_names=["stack_tags", "images", "metrics", "sections"])
    return project


@router.patch("/{project_id}/", response_model=ProjectDetail, dependencies=[Depends(require_admin)])
async def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: AsyncSession = Depends(get_db),
):
    project = await _load_project(db, project_id)
    updates = payload.model_dump(exclude_unset=True)
    skill_ids = updates.pop("stack_skill_ids", None)

    _replace_nested(project, payload)
    if skill_ids is not None:
        project.stack_tags = await _resolve_skills(db, skill_ids)

    if "is_published" in payload.model_fields_set:
        if project.is_published and project.published_at is None:
            project.published_at = datetime.now(timezone.utc).replace(tzinfo=None)
        elif not project.is_published:
            project.published_at = None

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Project slug already exists.") from exc
    await db.refresh(project, attribute_names=["stack_tags", "images", "metrics", "sections"])
    return project


@router.delete("/{project_id}/", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_admin)])
async def delete_project(project_id: int, db: AsyncSession = Depends(get_db)):
    project = await _load_project(db, project_id)
    await db.delete(project)
    await db.commit()


@router.get("/{slug}/", response_model=ProjectDetail)
async def get_project(slug: str, db: AsyncSession = Depends(get_db)):
    stmt = (
        select(Project)
        .options(*PROJECT_RELATIONS)
        .where(Project.slug == slug, Project.is_published.is_(True))
    )
    project = (await db.execute(stmt)).scalar_one_or_none()
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    return project
