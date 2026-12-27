from logging.config import fileConfig

from sqlalchemy import create_engine
from sqlalchemy.engine import URL

from alembic import context

from app.database import Base
import app.models
from app.config.settings import settings


# Configuración de Alembic
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# Metadata de los modelos para autogenerate
target_metadata = Base.metadata

if settings.db_name != "medical_cms_test":
    raise RuntimeError(
        "Migraciones bloqueadas: Alembic solo puede operar "
        "sobre medical_cms_test durante esta etapa."
    )

# URL de conexión construida de forma segura.
# URL.create() gestiona correctamente caracteres especiales
# presentes en las credenciales.
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=settings.db_user,
    password=settings.db_password,
    host=settings.db_host,
    port=settings.db_port,
    database=settings.db_name,
)


def run_migrations_offline() -> None:
    """
    Ejecuta las migraciones en modo offline.

    No establece una conexión directa con PostgreSQL.
    Genera las instrucciones SQL utilizando la URL configurada.
    """

    url = DATABASE_URL.render_as_string(hide_password=True)

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Ejecuta las migraciones en modo online.

    Crea un motor de conexión independiente para Alembic
    y lo cierra al finalizar las migraciones.
    """

    connectable = create_engine(DATABASE_URL)

    try:
        with connectable.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
            )

            with context.begin_transaction():
                context.run_migrations()

    finally:
        connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()