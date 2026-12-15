"""Add project case-study fields and related content tables.

Revision ID: 20261215_case_studies
Revises: 20261109_social_platforms
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261215_case_studies"
down_revision: Union[str, None] = "20261109_social_platforms"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    project_status = sa.Enum(
        "planned",
        "in_progress",
        "completed",
        "maintained",
        "archived",
        name="projectstatus",
    )
    project_status.create(op.get_bind(), checkfirst=True)

    section_type = sa.Enum(
        "problem",
        "solution",
        "architecture",
        "challenge",
        "outcome",
        "lesson",
        "other",
        name="projectsectiontype",
    )

    op.alter_column(
        "projects",
        "summary",
        existing_type=sa.String(length=500),
        type_=sa.String(length=2000),
        existing_nullable=False,
    )
    op.add_column(
        "projects",
        sa.Column("is_published", sa.Boolean(), server_default=sa.text("true"), nullable=False),
    )
    op.add_column(
        "projects",
        sa.Column(
            "status",
            project_status,
            server_default=sa.text("'completed'"),
            nullable=False,
        ),
    )
    op.add_column("projects", sa.Column("role", sa.String(length=255), server_default="", nullable=False))
    op.add_column(
        "projects",
        sa.Column("project_type", sa.String(length=255), server_default="", nullable=False),
    )
    op.add_column("projects", sa.Column("start_date", sa.Date(), nullable=True))
    op.add_column("projects", sa.Column("end_date", sa.Date(), nullable=True))
    op.add_column("projects", sa.Column("problem", sa.Text(), server_default="", nullable=False))
    op.add_column("projects", sa.Column("solution", sa.Text(), server_default="", nullable=False))
    op.add_column(
        "projects",
        sa.Column("architecture_summary", sa.Text(), server_default="", nullable=False),
    )
    op.add_column("projects", sa.Column("challenge", sa.Text(), server_default="", nullable=False))
    op.add_column("projects", sa.Column("outcome", sa.Text(), server_default="", nullable=False))
    op.add_column("projects", sa.Column("team_size", sa.Integer(), nullable=True))
    op.add_column(
        "projects",
        sa.Column("display_order", sa.Integer(), server_default="0", nullable=False),
    )
    op.add_column(
        "projects",
        sa.Column("updated_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
    )
    op.add_column("projects", sa.Column("published_at", sa.DateTime(), nullable=True))

    op.create_index(op.f("ix_projects_is_published"), "projects", ["is_published"], unique=False)
    op.create_index(op.f("ix_projects_status"), "projects", ["status"], unique=False)
    op.create_index(op.f("ix_projects_display_order"), "projects", ["display_order"], unique=False)

    op.create_table(
        "project_metrics",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("label", sa.String(length=120), nullable=False),
        sa.Column("value", sa.String(length=120), nullable=False),
        sa.Column("unit", sa.String(length=80), server_default="", nullable=False),
        sa.Column("source_url", sa.String(length=500), nullable=True),
        sa.Column("display_order", sa.Integer(), server_default="0", nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
    )
    op.create_table(
        "project_sections",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("project_id", sa.Integer(), nullable=False),
        sa.Column("section_type", section_type, nullable=False),
        sa.Column("heading", sa.String(length=255), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("display_order", sa.Integer(), server_default="0", nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
    )


def downgrade() -> None:
    op.drop_table("project_sections")
    op.drop_table("project_metrics")
    op.drop_index(op.f("ix_projects_display_order"), table_name="projects")
    op.drop_index(op.f("ix_projects_status"), table_name="projects")
    op.drop_index(op.f("ix_projects_is_published"), table_name="projects")
    op.drop_column("projects", "published_at")
    op.drop_column("projects", "updated_at")
    op.drop_column("projects", "display_order")
    op.drop_column("projects", "team_size")
    op.drop_column("projects", "outcome")
    op.drop_column("projects", "challenge")
    op.drop_column("projects", "architecture_summary")
    op.drop_column("projects", "solution")
    op.drop_column("projects", "problem")
    op.drop_column("projects", "end_date")
    op.drop_column("projects", "start_date")
    op.drop_column("projects", "project_type")
    op.drop_column("projects", "role")
    op.drop_column("projects", "status")
    op.drop_column("projects", "is_published")
    op.alter_column(
        "projects",
        "summary",
        existing_type=sa.String(length=2000),
        type_=sa.String(length=500),
        existing_nullable=False,
    )
    op.execute("DROP TYPE projectsectiontype")
    op.execute("DROP TYPE projectstatus")
