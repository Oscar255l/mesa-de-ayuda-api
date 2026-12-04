"""Esquemas de Pydantic: validan lo que entra a la API y dan forma a lo que sale."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import Categoria, Estado, Prioridad, Rol


# ---------- Autenticación ----------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Usuarios ----------
class UsuarioResumen(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    rol: Rol


class UsuarioCrear(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    correo: EmailStr
    contrasena: str = Field(min_length=8, max_length=128)
    rol: Rol = Rol.solicitante


class UsuarioLeer(UsuarioResumen):
    correo: EmailStr
    activo: bool
    creado_en: datetime


# ---------- Reportes ----------
class ReporteResumen(BaseModel):
    total: int
    por_estado: dict[str, int]
    horas_promedio_cierre: float | None


# ---------- Tickets ----------
class TicketCrear(BaseModel):
    titulo: str = Field(min_length=3, max_length=150)
    descripcion: str = Field(min_length=1)
    categoria: Categoria
    prioridad: Prioridad = Prioridad.media


class TicketActualizar(BaseModel):
    """Todos los campos son opcionales: solo se cambia lo que se envía."""

    estado: Estado | None = None
    prioridad: Prioridad | None = None
    tecnico_id: int | None = None


class TicketLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    categoria: Categoria
    prioridad: Prioridad
    estado: Estado
    solicitante: UsuarioResumen
    tecnico: UsuarioResumen | None
    creado_en: datetime
    actualizado_en: datetime
    cerrado_en: datetime | None


# ---------- Comentarios ----------
class ComentarioCrear(BaseModel):
    texto: str = Field(min_length=1, max_length=2000)


class ComentarioLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    autor_id: int
    texto: str
    creado_en: datetime


class TicketDetalle(TicketLeer):
    comentarios: list[ComentarioLeer]


# ---------- Historial ----------
class HistorialLeer(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    accion: str
    valor_anterior: str | None
    valor_nuevo: str | None
    fecha: datetime
