"""create submissions table

Revision ID: 20260501_0002
Revises: 20260501_0001
Create Date: 2026-05-01 20:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20260501_0002"
down_revision: str | None = "20260501_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "submissions",
        sa.Column("id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("submitter_email", sa.String(length=255), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("age", sa.Integer(), nullable=False),
        sa.Column("place_of_living", sa.String(length=255), nullable=False),
        sa.Column("gender", sa.String(length=64), nullable=False),
        sa.Column("country_of_origin", sa.String(length=128), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("photo_object_key", sa.String(length=512), nullable=False),
        sa.Column("photo_url", sa.String(length=1024), nullable=False),
        sa.Column("classification_result", sa.String(length=128), nullable=False),
        sa.Column("classification_reason", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_submissions_id"), "submissions", ["id"], unique=False)
    op.create_index(
        op.f("ix_submissions_submitter_email"), "submissions", ["submitter_email"], unique=False
    )
    op.create_index(op.f("ix_submissions_age"), "submissions", ["age"], unique=False)
    op.create_index(
        op.f("ix_submissions_place_of_living"), "submissions", ["place_of_living"], unique=False
    )
    op.create_index(op.f("ix_submissions_gender"), "submissions", ["gender"], unique=False)
    op.create_index(
        op.f("ix_submissions_country_of_origin"), "submissions", ["country_of_origin"], unique=False
    )
    op.create_index(op.f("ix_submissions_created_at"), "submissions", ["created_at"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_submissions_created_at"), table_name="submissions")
    op.drop_index(op.f("ix_submissions_country_of_origin"), table_name="submissions")
    op.drop_index(op.f("ix_submissions_gender"), table_name="submissions")
    op.drop_index(op.f("ix_submissions_place_of_living"), table_name="submissions")
    op.drop_index(op.f("ix_submissions_age"), table_name="submissions")
    op.drop_index(op.f("ix_submissions_submitter_email"), table_name="submissions")
    op.drop_index(op.f("ix_submissions_id"), table_name="submissions")
    op.drop_table("submissions")
