"""updates

Revision ID: c3ca97013f28
Revises: 84d5c639d8c6
Create Date: 2025-10-28 21:43:45.014259

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c3ca97013f28"
down_revision: Union[str, Sequence[str], None] = "84d5c639d8c6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "quiz_attempts", sa.Column("attempt_finished", sa.DateTime(), nullable=True)
    )


def downgrade() -> None:
    op.drop_column("quiz_attempts", "attempt_finished")
