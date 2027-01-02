
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from app.database import Base
import app.models
from app.config.settings import settings


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# Producción permanece fuera del alcance de Alembic.
if settings.db_name == "medical_cms":
    raise RuntimeError(
        "Alembic está deshabilitado para la base de producción."
    )

# Lista explícita de bases autorizadas.
ALLOWED_DATABASES = {
    "medical_cms_test",
    "medical_cms_bootstrap_check_20261228",
    "medical_cms_legacy_check_20261228_165527",
    "medical_cms_restore_check_20261228",
}

if settings.db_name not in ALLOWED_DATABASES:
    raise RuntimeError(
        f"Base de datos no autorizada para Alembic: {settings.db_name}"
    )


target_metadata = Base.metadata

DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=settings.db_user,
    password=settings.db_password,
    host=settings.db_host,
    port=settings.db_port,
    database=settings.db_name,
)


def run_migrations_offline() -> None:
    context.configure(
        url=DATABASE_URL.render_as_string(hide_password=True),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = create_engine(DATABASE_URL)

    try:
        with connectable.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
            )

            with context.begin_transaction():
                context.run_migrations()
    finally:
        connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
