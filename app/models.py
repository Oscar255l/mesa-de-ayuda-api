"""Tablas de la base de datos (modelos de SQLAlchemy)."""

import enum
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Rol(str, enum.Enum):
    solicitante = "solicitante"
    tecnico = "tecnico"
    admin = "admin"


class Categoria(str, enum.Enum):
    hardware = "hardware"
    software = "software"
    red = "red"
    accesos = "accesos"


class Prioridad(str, enum.Enum):
    baja = "baja"
    media = "media"
    alta = "alta"


class Estado(str, enum.Enum):
    abierto = "abierto"
    en_progreso = "en_progreso"
    resuelto = "resuelto"
    cerrado = "cerrado"


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100))
    correo: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    hash_contrasena: Mapped[str] = mapped_column(String(255))
    rol: Mapped[Rol] = mapped_column(Enum(Rol, name="rol"), default=Rol.solicitante)
    activo: Mapped[bool] = mapped_column(Boolean, default=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(String(150))
    descripcion: Mapped[str] = mapped_column(Text)
    categoria: Mapped[Categoria] = mapped_column(Enum(Categoria, name="categoria"))
    prioridad: Mapped[Prioridad] = mapped_column(
        Enum(Prioridad, name="prioridad"), default=Prioridad.media
    )
    estado: Mapped[Estado] = mapped_column(
        Enum(Estado, name="estado"), default=Estado.abierto, index=True
    )
    solicitante_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    tecnico_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"))
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    # Se llena al cerrar el ticket; sirve para el reporte de tiempo promedio de cierre
    cerrado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    solicitante: Mapped[Usuario] = relationship(foreign_keys=[solicitante_id])
    tecnico: Mapped[Usuario | None] = relationship(foreign_keys=[tecnico_id])
    comentarios: Mapped[list["Comentario"]] = relationship(
        back_populates="ticket", order_by=lambda: (Comentario.creado_en, Comentario.id)
    )


class Comentario(Base):
    __tablename__ = "comentarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), index=True)
    autor_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    texto: Mapped[str] = mapped_column(Text)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    ticket: Mapped[Ticket] = relationship(back_populates="comentarios")


class Historial(Base):
    """Bitácora: una fila por cada cambio (estado, técnico asignado, etc.)."""

    __tablename__ = "historial"

    id: Mapped[int] = mapped_column(primary_key=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), index=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    accion: Mapped[str] = mapped_column(String(50))
    valor_anterior: Mapped[str | None] = mapped_column(String(255))
    valor_nuevo: Mapped[str | None] = mapped_column(String(255))
    fecha: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
