from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.project import ProjectSectionType, ProjectStatus
from app.schemas.skill import SkillOut


class ProjectImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    image_url: str
    caption: str
    display_order: int


class ProjectImageCreate(BaseModel):
    image_url: str = Field(max_length=500)
    caption: str = Field(default="", max_length=255)
    display_order: int = 0


class ProjectMetricOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    label: str
    value: str
    unit: str
    source_url: str | None
    display_order: int


class ProjectMetricCreate(BaseModel):
    label: str = Field(min_length=1, max_length=120)
    value: str = Field(min_length=1, max_length=120)
    unit: str = Field(default="", max_length=80)
    source_url: str | None = Field(default=None, max_length=500)
    display_order: int = 0


class ProjectSectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    section_type: ProjectSectionType
    heading: str
    content: str
    display_order: int


class ProjectSectionCreate(BaseModel):
    section_type: ProjectSectionType = ProjectSectionType.other
    heading: str = Field(min_length=1, max_length=255)
    content: str = Field(min_length=1)
    display_order: int = 0


class ProjectListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    slug: str
    summary: str
    cover_image_url: str | None
    repo_url: str | None
    live_url: str | None
    featured: bool
    status: ProjectStatus
    role: str
    project_type: str
    start_date: date | None
    end_date: date | None
    outcome: str
    display_order: int
    created_at: datetime
    stack_tags: list[SkillOut] = []


class ProjectDetail(ProjectListItem):
    description: str
    problem: str
    solution: str
    architecture_summary: str
    challenge: str
    team_size: int | None
    is_published: bool
    published_at: datetime | None
    updated_at: datetime
    images: list[ProjectImageOut] = []
    metrics: list[ProjectMetricOut] = []
    sections: list[ProjectSectionOut] = []


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=1, max_length=220)
    summary: str = Field(default="", max_length=2000)
    description: str = ""
    cover_image_url: str | None = Field(default=None, max_length=500)
    repo_url: str | None = Field(default=None, max_length=500)
    live_url: str | None = Field(default=None, max_length=500)
    featured: bool = False
    is_published: bool = True
    status: ProjectStatus = ProjectStatus.completed
    role: str = Field(default="", max_length=255)
    project_type: str = Field(default="", max_length=255)
    start_date: date | None = None
    end_date: date | None = None
    problem: str = ""
    solution: str = ""
    architecture_summary: str = ""
    challenge: str = ""
    outcome: str = ""
    team_size: int | None = Field(default=None, ge=1)
    display_order: int = 0
    stack_skill_ids: list[int] = []
    images: list[ProjectImageCreate] = []
    metrics: list[ProjectMetricCreate] = []
    sections: list[ProjectSectionCreate] = []


class ProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    slug: str | None = Field(default=None, min_length=1, max_length=220)
    summary: str | None = Field(default=None, max_length=2000)
    description: str | None = None
    cover_image_url: str | None = Field(default=None, max_length=500)
    repo_url: str | None = Field(default=None, max_length=500)
    live_url: str | None = Field(default=None, max_length=500)
    featured: bool | None = None
    is_published: bool | None = None
    status: ProjectStatus | None = None
    role: str | None = Field(default=None, max_length=255)
    project_type: str | None = Field(default=None, max_length=255)
    start_date: date | None = None
    end_date: date | None = None
    problem: str | None = None
    solution: str | None = None
    architecture_summary: str | None = None
    challenge: str | None = None
    outcome: str | None = None
    team_size: int | None = Field(default=None, ge=1)
    display_order: int | None = None
    stack_skill_ids: list[int] | None = None
    images: list[ProjectImageCreate] | None = None
    metrics: list[ProjectMetricCreate] | None = None
    sections: list[ProjectSectionCreate] | None = None
