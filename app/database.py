"""Conexión a PostgreSQL con SQLAlchemy."""

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

# pool_pre_ping revisa que la conexión siga viva antes de usarla
engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    """Clase base de todas las tablas."""


def get_db() -> Generator[Session, None, None]:
    """Entrega una sesión por petición y la cierra al terminar (se usa con Depends)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
