from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from app.utils.enums.enums import UserRole

revision: str = "8341d992b579"
down_revision: Union[str, Sequence[str], None] = "dc5adfb0ea7e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "questions",
        sa.Column("title", sa.String(length=255), nullable=False, unique=True),
        sa.Column("answers", sa.PickleType(), nullable=False),
        sa.Column("correct_answers", sa.String(length=255), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "quizzes",
        sa.Column("title", sa.String(length=50), nullable=False),
        sa.Column("description", sa.String(length=255), nullable=False),
        sa.Column("frequency", sa.Integer(), nullable=False),
        sa.Column("company_id", sa.UUID(), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["company_id"],
            ["companies.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "quiz_questions",
        sa.Column("quiz_id", sa.UUID(), nullable=True),
        sa.Column("question_id", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(
            ["question_id"],
            ["questions.id"],
        ),
        sa.ForeignKeyConstraint(
            ["quiz_id"],
            ["quizzes.id"],
        ),
    )
    op.alter_column(
        "memberships",
        "role",
        existing_type=sa.VARCHAR(length=255),
        default=UserRole.USER.value,
    )


def downgrade() -> None:
    op.alter_column(
        "memberships", "role", existing_type=sa.VARCHAR(length=255), nullable=True
    )
    op.drop_table("quiz_questions")
    op.drop_table("quizzes")
    op.drop_table("questions")
