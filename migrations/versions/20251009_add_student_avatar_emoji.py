"""
Add avatar_emoji to students

Revision ID: 20251009_add_avatar_emoji
Revises: 20251008_add_ended_column
Create Date: 2025-10-09
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '20251009_add_avatar_emoji'
down_revision = '20251008_add_ended_column'
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column('students', sa.Column('avatar_emoji', sa.String(length=8), nullable=True))


def downgrade() -> None:
    op.drop_column('students', 'avatar_emoji')
