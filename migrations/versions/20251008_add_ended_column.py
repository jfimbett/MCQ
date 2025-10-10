"""add ended column to course_sessions

Revision ID: 20251008_add_ended_column
Revises: 20251007_initial_schema
Create Date: 2025-10-08
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '20251008_add_ended_column'
down_revision = '20251007_initial_schema'
branch_labels = None
depends_on = None

def upgrade():
    op.add_column('course_sessions', sa.Column('ended', sa.Boolean(), nullable=False, server_default=sa.text('false')))
    op.alter_column('course_sessions', 'ended', server_default=None)


def downgrade():
    op.drop_column('course_sessions', 'ended')
