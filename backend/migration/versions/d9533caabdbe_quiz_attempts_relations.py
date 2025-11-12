"""quiz attempts relations

Revision ID: d9533caabdbe
Revises: 52dd97fc4d59
Create Date: 2025-10-21 14:54:44.971296

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d9533caabdbe"
down_revision: Union[str, Sequence[str], None] = "52dd97fc4d59"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("quiz_attempts", "score", existing_type=sa.INTEGER())
    op.alter_column("quiz_attempts", "is_completed", existing_type=sa.BOOLEAN())
    op.alter_column("quiz_attempts", "user_id", existing_type=sa.UUID())
    op.alter_column("quiz_attempts", "quiz_id", existing_type=sa.UUID())
    op.alter_column(
        "users",
        "total_score",
        existing_type=sa.INTEGER(),
    )


def downgrade() -> None:
    op.alter_column("users", "total_score", existing_type=sa.INTEGER(), nullable=True)
    op.alter_column("quiz_attempts", "quiz_id", existing_type=sa.UUID(), nullable=True)
    op.alter_column("quiz_attempts", "user_id", existing_type=sa.UUID(), nullable=True)
    op.alter_column(
        "quiz_attempts", "is_completed", existing_type=sa.BOOLEAN(), nullable=True
    )
    op.alter_column("quiz_attempts", "score", existing_type=sa.INTEGER(), nullable=True)
