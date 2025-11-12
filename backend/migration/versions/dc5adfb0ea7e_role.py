from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "dc5adfb0ea7e"
down_revision: Union[str, Sequence[str], None] = "0496c25b479b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("memberships", sa.Column("role", sa.String(length=255)))


def downgrade() -> None:
    op.drop_column("memberships", "role")
