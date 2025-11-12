"""quiz attempt

Revision ID: 52dd97fc4d59
Revises: f9770581ffca
Create Date: 2025-10-21 14:50:47.563344

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "52dd97fc4d59"
down_revision: Union[str, Sequence[str], None] = "f9770581ffca"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "quiz_attempts",
        sa.Column("score", sa.Integer()),
        sa.Column("is_completed", sa.Boolean()),
        sa.Column("attempt_created", sa.DateTime(), nullable=True),
        sa.Column("attempt_continued", sa.DateTime(), nullable=True),
        sa.Column("user_id", sa.UUID()),
        sa.Column("quiz_id", sa.UUID()),
        sa.Column("id", sa.UUID()),
        sa.ForeignKeyConstraint(
            ["quiz_id"],
            ["quizzes.id"],
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.add_column("users", sa.Column("total_score", sa.Integer()))


def downgrade() -> None:
    op.drop_column("users", "total_score")
    op.drop_table("quiz_attempts")
