"""tambah kolom deskripsi

Revision ID: e0ca1e147954
Revises: d333f29e092d
Create Date: 2026-12-15 11:44:49.897266

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e0ca1e147954'
down_revision: Union[str, Sequence[str], None] = 'd333f29e092d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
