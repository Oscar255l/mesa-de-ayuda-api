"""Dependencias compartidas: sesión de base de datos, usuario del token y permisos por rol."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Rol, Usuario
from app.security import leer_token

DbSesion = Annotated[Session, Depends(get_db)]

# Le dice a FastAPI (y al botón "Authorize" de /docs) dónde se pide el token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_usuario_actual(db: DbSesion, token: Annotated[str, Depends(oauth2_scheme)]) -> Usuario:
    error = HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "Token no válido o vencido",
        headers={"WWW-Authenticate": "Bearer"},
    )
    usuario_id = leer_token(token)
    if usuario_id is None:
        raise error
    usuario = db.get(Usuario, usuario_id)
    if usuario is None or not usuario.activo:
        raise error
    return usuario


UsuarioActual = Annotated[Usuario, Depends(get_usuario_actual)]


def requiere_rol(*roles: Rol):
    """Crea una dependencia que solo deja pasar a los roles indicados."""

    def verificar(usuario: UsuarioActual) -> Usuario:
        if usuario.rol not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "No tienes permiso para esta acción")
        return usuario

    return verificar


SoloAdmin = Annotated[Usuario, Depends(requiere_rol(Rol.admin))]
TecnicoOAdmin = Annotated[Usuario, Depends(requiere_rol(Rol.tecnico, Rol.admin))]
SolicitanteOAdmin = Annotated[Usuario, Depends(requiere_rol(Rol.solicitante, Rol.admin))]
