"""Pruebas de login, tokens y gestión de usuarios."""

from app.models import Usuario
from tests.conftest import CONTRASENA


def test_login_correcto_devuelve_token(client, usuarios):
    respuesta = client.post("/auth/login", data={"username": "ana@prueba.com", "password": CONTRASENA})
    assert respuesta.status_code == 200
    assert respuesta.json()["token_type"] == "bearer"
    assert respuesta.json()["access_token"]


def test_login_con_contrasena_incorrecta(client, usuarios):
    respuesta = client.post("/auth/login", data={"username": "ana@prueba.com", "password": "mala"})
    assert respuesta.status_code == 401


def test_login_con_correo_inexistente_da_el_mismo_error(client, usuarios):
    respuesta = client.post("/auth/login", data={"username": "nadie@prueba.com", "password": CONTRASENA})
    assert respuesta.status_code == 401
    assert respuesta.json()["detail"] == "Correo o contraseña incorrectos"


def test_usuario_inactivo_no_puede_entrar(client, usuarios, db):
    usuarios["ana"].activo = False
    db.flush()
    respuesta = client.post("/auth/login", data={"username": "ana@prueba.com", "password": CONTRASENA})
    assert respuesta.status_code == 401


def test_sin_token_responde_401(client):
    assert client.get("/usuarios/me").status_code == 401


def test_token_alterado_responde_401(client, login):
    cabecera = login("ana")
    cabecera["Authorization"] += "x"
    assert client.get("/usuarios/me", headers=cabecera).status_code == 401


def test_mi_perfil(client, login):
    respuesta = client.get("/usuarios/me", headers=login("tomas"))
    assert respuesta.status_code == 200
    assert respuesta.json()["correo"] == "tomas@prueba.com"
    assert "hash_contrasena" not in respuesta.json()  # nunca se expone el hash


def test_admin_crea_usuario_con_contrasena_cifrada(client, login, db):
    nuevo = {"nombre": "Carlos", "correo": "carlos@prueba.com", "contrasena": "Segura123!", "rol": "tecnico"}
    respuesta = client.post("/usuarios", json=nuevo, headers=login("admin"))
    assert respuesta.status_code == 201

    guardado = db.get(Usuario, respuesta.json()["id"])
    assert guardado.hash_contrasena != "Segura123!"
    assert guardado.hash_contrasena.startswith("$argon2")


def test_correo_duplicado_responde_409(client, login):
    nuevo = {"nombre": "Otra Ana", "correo": "ana@prueba.com", "contrasena": "Segura123!"}
    assert client.post("/usuarios", json=nuevo, headers=login("admin")).status_code == 409


def test_solo_admin_crea_usuarios(client, login):
    nuevo = {"nombre": "Intruso", "correo": "x@prueba.com", "contrasena": "Segura123!", "rol": "admin"}
    assert client.post("/usuarios", json=nuevo, headers=login("ana")).status_code == 403
    assert client.post("/usuarios", json=nuevo, headers=login("tomas")).status_code == 403


def test_cors_permite_la_web_de_react(client):
    respuesta = client.options(
        "/auth/login",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"},
    )
    assert respuesta.status_code == 200
    assert respuesta.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_cors_rechaza_otros_sitios(client):
    respuesta = client.options(
        "/auth/login",
        headers={"Origin": "https://sitio-malicioso.com", "Access-Control-Request-Method": "POST"},
    )
    assert "access-control-allow-origin" not in respuesta.headers
