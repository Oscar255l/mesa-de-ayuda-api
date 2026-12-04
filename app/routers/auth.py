"""Login: cambia correo y contraseña por un token JWT."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.deps import DbSesion
from app.models import Usuario
from app.schemas import Token
from app.security import crear_token, verificar_contrasena

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSesion):
    # El estándar OAuth2 llama "username" al campo; aquí va el correo
    usuario = db.scalar(select(Usuario).where(Usuario.correo == form.username.lower()))
    contrasena_ok = verificar_contrasena(form.password, usuario.hash_contrasena if usuario else None)

    # Mismo mensaje para correo inexistente y contraseña mala: no damos pistas
    if usuario is None or not contrasena_ok or not usuario.activo:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Correo o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return Token(access_token=crear_token(usuario.id, usuario.rol))
