"""Preparación compartida por todas las pruebas.

- Usa una base de datos aparte (<tu_base>_test) para no tocar tus datos.
- Cada prueba corre dentro de una transacción que se deshace al final,
  así cada una empieza con la base vacía.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.config import settings
from app.database import Base, get_db
from app.main import app
from app.models import Rol, Usuario
from app.security import hashear_contrasena

_url = make_url(settings.database_url)
URL_PRUEBAS = _url.set(database=f"{_url.database}_test")

CONTRASENA = "Prueba12345!"
_HASH = hashear_contrasena(CONTRASENA)  # una sola vez: Argon2 es lento a propósito


def _crear_base_si_no_existe() -> None:
    motor = create_engine(URL_PRUEBAS.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with motor.connect() as conexion:
        existe = conexion.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :nombre"),
            {"nombre": URL_PRUEBAS.database},
        )
        if not existe:
            conexion.execute(text(f'CREATE DATABASE "{URL_PRUEBAS.database}"'))
    motor.dispose()


@pytest.fixture(scope="session")
def engine():
    _crear_base_si_no_existe()
    motor = create_engine(URL_PRUEBAS)
    Base.metadata.drop_all(motor)
    Base.metadata.create_all(motor)
    yield motor
    Base.metadata.drop_all(motor)
    motor.dispose()


@pytest.fixture
def db(engine):
    with engine.connect() as conexion:
        transaccion = conexion.begin()
        # Los commit() de los endpoints se vuelven "savepoints" dentro de esta transacción
        sesion = Session(bind=conexion, join_transaction_mode="create_savepoint")
        yield sesion
        sesion.close()
        transaccion.rollback()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as cliente:
        yield cliente
    app.dependency_overrides.clear()


@pytest.fixture
def usuarios(db):
    """Crea un usuario de cada tipo y los devuelve por nombre corto."""
    datos = {
        "ana": ("Ana", "ana@prueba.com", Rol.solicitante),
        "bea": ("Bea", "bea@prueba.com", Rol.solicitante),
        "tomas": ("Tomás", "tomas@prueba.com", Rol.tecnico),
        "luis": ("Luis", "luis@prueba.com", Rol.tecnico),
        "admin": ("Admin", "admin@prueba.com", Rol.admin),
    }
    creados = {}
    for clave, (nombre, correo, rol) in datos.items():
        usuario = Usuario(nombre=nombre, correo=correo, rol=rol, hash_contrasena=_HASH)
        db.add(usuario)
        creados[clave] = usuario
    db.flush()
    return creados


@pytest.fixture
def login(client, usuarios):
    """login("ana") devuelve la cabecera Authorization lista para usar."""

    def _login(clave: str) -> dict[str, str]:
        respuesta = client.post(
            "/auth/login",
            data={"username": usuarios[clave].correo, "password": CONTRASENA},
        )
        assert respuesta.status_code == 200, respuesta.text
        return {"Authorization": f"Bearer {respuesta.json()['access_token']}"}

    return _login
