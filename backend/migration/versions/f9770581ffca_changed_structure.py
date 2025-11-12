"""changed structure

Revision ID: f9770581ffca
Revises: 63c2d11a6699
Create Date: 2025-10-20 14:53:15.182131

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "f9770581ffca"
down_revision: Union[str, Sequence[str], None] = "63c2d11a6699"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "answers",
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("is_correct", sa.Boolean(), nullable=False),
        sa.Column("question_id", sa.UUID(), nullable=False),
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["question_id"],
            ["questions.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.drop_table("quiz_questions")
    op.add_column("questions", sa.Column("quiz_id", sa.UUID(), nullable=False))
    op.create_foreign_key(None, "questions", "quizzes", ["quiz_id"], ["id"])
    op.drop_column("questions", "answers")
    op.drop_column("questions", "correct_answers")


def downgrade() -> None:
    op.add_column(
        "questions",
        sa.Column(
            "correct_answers", postgresql.BYTEA(), autoincrement=False, nullable=False
        ),
    )
    op.add_column(
        "questions",
        sa.Column("answers", postgresql.BYTEA(), autoincrement=False, nullable=False),
    )
    op.drop_constraint(None, "questions", type_="foreignkey")
    op.drop_column("questions", "quiz_id")
    op.create_table(
        "quiz_questions",
        sa.Column("quiz_id", sa.UUID(), autoincrement=False, nullable=True),
        sa.Column("question_id", sa.UUID(), autoincrement=False, nullable=True),
        sa.ForeignKeyConstraint(
            ["question_id"],
            ["questions.id"],
            name=op.f("quiz_questions_question_id_fkey"),
        ),
        sa.ForeignKeyConstraint(
            ["quiz_id"], ["quizzes.id"], name=op.f("quiz_questions_quiz_id_fkey")
        ),
    )
    op.drop_table("answers")
