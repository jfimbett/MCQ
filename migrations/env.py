from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool, create_engine
from alembic import context
import os
import sys

# allow 'app' import
sys.path.append(os.path.dirname(os.path.abspath(__file__ + '/..')))

from app.models.base import Base  # noqa: E402
from app.models import quiz  # noqa: F401,E402
from app.core.config import get_settings  # noqa: E402

config = context.config
fileConfig(config.config_file_name)

target_metadata = Base.metadata
settings = get_settings()
DB_URL = settings.database_url

def run_migrations_offline():
    # prefer application DATABASE_URL to ensure same DB as runtime
    url = DB_URL or config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    # prefer application DATABASE_URL to ensure same DB as runtime
    url = DB_URL or config.get_section_option(config.config_ini_section, "sqlalchemy.url")
    connectable = create_engine(url, poolclass=pool.NullPool)

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
