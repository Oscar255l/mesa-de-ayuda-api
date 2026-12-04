"""Contraseñas (hash con Argon2) y tokens JWT."""

from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.config import settings
from app.models import Rol

# PasswordHash.recommended() usa Argon2, el algoritmo que hoy recomiendan OWASP y FastAPI
_hasher = PasswordHash.recommended()

# Se usa cuando el correo no existe, para que el login tarde lo mismo
# y no revele qué correos están registrados (ataque de tiempo).
_HASH_FALSO = _hasher.hash("contrasena-que-no-existe")


def hashear_contrasena(contrasena: str) -> str:
    return _hasher.hash(contrasena)


def verificar_contrasena(contrasena: str, hash_guardado: str | None) -> bool:
    try:
        return _hasher.verify(contrasena, hash_guardado or _HASH_FALSO)
    except Exception:  # hash corrupto o en otro formato
        return False


def crear_token(usuario_id: int, rol: Rol) -> str:
    expira = datetime.now(timezone.utc) + timedelta(minutes=settings.minutos_token)
    datos = {"sub": str(usuario_id), "rol": rol.value, "exp": expira}
    return jwt.encode(datos, settings.secret_key, algorithm=settings.algoritmo_jwt)


def leer_token(token: str) -> int | None:
    """Devuelve el id del usuario si el token es válido y no ha vencido; si no, None."""
    try:
        datos = jwt.decode(token, settings.secret_key, algorithms=[settings.algoritmo_jwt])
        return int(datos["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return None
