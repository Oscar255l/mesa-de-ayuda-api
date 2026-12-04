"""Usuarios: solo el admin crea y lista; cualquiera puede ver su propio perfil."""

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.deps import DbSesion, SoloAdmin, UsuarioActual
from app.models import Usuario
from app.schemas import UsuarioCrear, UsuarioLeer
from app.security import hashear_contrasena

router = APIRouter(prefix="/usuarios", tags=["usuarios"])


@router.post("", response_model=UsuarioLeer, status_code=status.HTTP_201_CREATED)
def crear_usuario(datos: UsuarioCrear, db: DbSesion, admin: SoloAdmin):
    correo = datos.correo.lower()
    if db.scalar(select(Usuario).where(Usuario.correo == correo)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Ya existe un usuario con ese correo")
    usuario = Usuario(
        nombre=datos.nombre,
        correo=correo,
        rol=datos.rol,
        hash_contrasena=hashear_contrasena(datos.contrasena),
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


@router.get("", response_model=list[UsuarioLeer])
def listar_usuarios(db: DbSesion, admin: SoloAdmin):
    return db.scalars(select(Usuario).order_by(Usuario.id)).all()


@router.get("/me", response_model=UsuarioLeer)
def mi_perfil(usuario: UsuarioActual):
    return usuario
