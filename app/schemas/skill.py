from pydantic import BaseModel, ConfigDict, Field

from app.models.skill import SkillCategory, SkillProficiency


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    category: SkillCategory
    proficiency: SkillProficiency
    icon: str | None
    display_order: int


class SkillCreate(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    category: SkillCategory = SkillCategory.other
    proficiency: SkillProficiency = SkillProficiency.comfortable
    icon: str | None = Field(default=None, max_length=100)
    display_order: int = 0


class SkillUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=80)
    category: SkillCategory | None = None
    proficiency: SkillProficiency | None = None
    icon: str | None = Field(default=None, max_length=100)
    display_order: int | None = None
