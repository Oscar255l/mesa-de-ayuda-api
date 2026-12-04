"""Dependencias compartidas por los routers.

TEMPORAL (semana 1): el usuario que hace la petición se indica con la cabecera
X-Usuario-Id. En la semana 2 esto se reemplaza por el token JWT del login,
sin tener que cambiar los endpoints.
"""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Usuario

DbSesion = Annotated[Session, Depends(get_db)]


def get_usuario_actual(
    db: DbSesion,
    x_usuario_id: Annotated[int, Header(description="Temporal: id del usuario que actúa")],
) -> Usuario:
    usuario = db.get(Usuario, x_usuario_id)
    if usuario is None or not usuario.activo:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Usuario no válido")
    return usuario


UsuarioActual = Annotated[Usuario, Depends(get_usuario_actual)]
