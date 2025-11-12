"""quiz modifications

Revision ID: d8a51352e761
Revises: d9533caabdbe
Create Date: 2025-10-21 17:13:48.013442

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d8a51352e761"
down_revision: Union[str, Sequence[str], None] = "d9533caabdbe"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "quiz_attempts", "score", existing_type=sa.INTEGER(), nullable=False
    )
    op.alter_column(
        "quiz_attempts", "is_completed", existing_type=sa.BOOLEAN(), nullable=False
    )
    op.alter_column("quiz_attempts", "user_id", existing_type=sa.UUID(), nullable=False)
    op.alter_column("quiz_attempts", "quiz_id", existing_type=sa.UUID(), nullable=False)
    op.alter_column("users", "total_score", existing_type=sa.INTEGER(), nullable=True)


def downgrade() -> None:
    op.alter_column("users", "total_score", existing_type=sa.INTEGER(), nullable=True)
    op.alter_column("quiz_attempts", "quiz_id", existing_type=sa.UUID(), nullable=True)
    op.alter_column("quiz_attempts", "user_id", existing_type=sa.UUID(), nullable=True)
    op.alter_column(
        "quiz_attempts", "is_completed", existing_type=sa.BOOLEAN(), nullable=True
    )
    op.alter_column("quiz_attempts", "score", existing_type=sa.INTEGER(), nullable=True)
