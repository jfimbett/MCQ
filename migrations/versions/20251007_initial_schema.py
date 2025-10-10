"""Initial schema from current models

Revision ID: 20251007_initial_schema
Revises: 
Create Date: 2025-10-07
"""

from alembic import op
import sqlalchemy as sa  # noqa: F401  # required for Alembic ops context
from sqlalchemy import inspect

# revision identifiers, used by Alembic.
revision = '20251007_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """Create all tables as defined in SQLAlchemy models.

    We rely on the application's declarative Base to ensure the runtime schema
    and migration schema start from the same point.
    """
    # Import inside function to avoid Alembic import-time issues
    from app.models.base import Base

    bind = op.get_bind()
    # Create all tables if they don't exist
    Base.metadata.create_all(bind=bind)


def downgrade():
    """Drop all tables created by the models.

    This is a coarse downgrade intended only for early development resets.
    """
    from app.models.base import Base

    bind = op.get_bind()
    # Drop all tables in reverse dependency order
    Base.metadata.drop_all(bind=bind)
