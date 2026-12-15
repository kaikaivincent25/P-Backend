from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import require_admin
from app.database import get_db
from app.models.skill import Skill
from app.schemas.skill import SkillCreate, SkillOut, SkillUpdate

router = APIRouter(prefix="/api/skills", tags=["skills"])


@router.get("/", response_model=list[SkillOut])
async def list_skills(db: AsyncSession = Depends(get_db)):
    stmt = select(Skill).order_by(Skill.category, Skill.display_order, Skill.name)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/", response_model=SkillOut, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_admin)])
async def create_skill(payload: SkillCreate, db: AsyncSession = Depends(get_db)):
    skill = Skill(**payload.model_dump())
    db.add(skill)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail="A skill with this name already exists.") from exc
    await db.refresh(skill)
    return skill


@router.patch("/{skill_id}/", response_model=SkillOut, dependencies=[Depends(require_admin)])
async def update_skill(
    skill_id: int,
    payload: SkillUpdate,
    db: AsyncSession = Depends(get_db),
):
    skill = await db.get(Skill, skill_id)
    if skill is None:
        raise HTTPException(status_code=404, detail="Skill not found.")

    updates = payload.model_dump(exclude_unset=True)
    if "name" in updates and updates["name"] is None:
        raise HTTPException(status_code=422, detail="name cannot be null.")
    for field, value in updates.items():
        setattr(skill, field, value)

    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise HTTPException(status_code=409, detail="A skill with this name already exists.") from exc
    await db.refresh(skill)
    return skill


@router.delete("/{skill_id}/", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_admin)])
async def delete_skill(skill_id: int, db: AsyncSession = Depends(get_db)):
    skill = await db.get(Skill, skill_id)
    if skill is None:
        raise HTTPException(status_code=404, detail="Skill not found.")
    await db.delete(skill)
    await db.commit()
