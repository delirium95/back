from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from app.utils.enums.enums import UserRole

revision: str = "63c2d11a6699"
down_revision: Union[str, Sequence[str], None] = "8341d992b579"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "memberships",
        "role",
        existing_type=sa.VARCHAR(length=255),
        nullable=True,
        default=UserRole.USER.value,
    )
    op.alter_column(
        "questions", "correct_answers", type_=sa.PickleType(), nullable=False
    )


def downgrade() -> None:
    op.drop_column("questions", "correct_answers")
    op.alter_column(
        "memberships", "role", existing_type=sa.VARCHAR(length=255), nullable=True
    )
