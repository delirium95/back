"""jsonb -> json

Revision ID: 84d5c639d8c6
Revises: 7f06aaaad5d9
Create Date: 2025-10-22 00:59:45.514847

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "84d5c639d8c6"
down_revision: Union[str, Sequence[str], None] = "7f06aaaad5d9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "quiz_results",
        "user_answers",
        existing_type=postgresql.JSONB(astext_type=sa.Text()),
        type_=sa.JSON(),
        existing_nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        "quiz_results",
        "user_answers",
        existing_type=sa.JSON(),
        type_=postgresql.JSONB(astext_type=sa.Text()),
        existing_nullable=False,
    )
