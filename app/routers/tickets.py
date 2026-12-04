"""Endpoints de tickets (semana 1: sin permisos por rol todavía)."""

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query, status
from sqlalchemy import select

from app.deps import DbSesion, UsuarioActual
from app.models import Comentario, Estado, Historial, Prioridad, Rol, Ticket, Usuario
from app.schemas import (
    ComentarioCrear,
    ComentarioLeer,
    HistorialLeer,
    TicketActualizar,
    TicketCrear,
    TicketDetalle,
    TicketLeer,
)

router = APIRouter(prefix="/tickets", tags=["tickets"])


def _obtener_ticket(db: DbSesion, ticket_id: int) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ticket no encontrado")
    return ticket


def _registrar(db, ticket_id, usuario_id, accion, anterior=None, nuevo=None) -> None:
    """Agrega una fila a la bitácora del ticket."""
    db.add(
        Historial(
            ticket_id=ticket_id,
            usuario_id=usuario_id,
            accion=accion,
            valor_anterior=anterior,
            valor_nuevo=nuevo,
        )
    )


@router.post("", response_model=TicketLeer, status_code=status.HTTP_201_CREATED)
def crear_ticket(datos: TicketCrear, db: DbSesion, usuario: UsuarioActual):
    ticket = Ticket(**datos.model_dump(), solicitante_id=usuario.id)
    db.add(ticket)
    db.flush()  # asigna el id antes de escribir el historial
    _registrar(db, ticket.id, usuario.id, "creado", nuevo=Estado.abierto.value)
    db.commit()
    db.refresh(ticket)
    return ticket


@router.get("", response_model=list[TicketLeer])
def listar_tickets(
    db: DbSesion,
    usuario: UsuarioActual,
    estado: Estado | None = None,
    prioridad: Prioridad | None = None,
    limite: int = Query(20, ge=1, le=100),
    desplazamiento: int = Query(0, ge=0),
):
    consulta = select(Ticket).order_by(Ticket.creado_en.desc())
    if estado:
        consulta = consulta.where(Ticket.estado == estado)
    if prioridad:
        consulta = consulta.where(Ticket.prioridad == prioridad)
    return db.scalars(consulta.offset(desplazamiento).limit(limite)).all()


@router.get("/{ticket_id}", response_model=TicketDetalle)
def ver_ticket(ticket_id: int, db: DbSesion, usuario: UsuarioActual):
    return _obtener_ticket(db, ticket_id)


@router.patch("/{ticket_id}", response_model=TicketLeer)
def actualizar_ticket(ticket_id: int, cambios: TicketActualizar, db: DbSesion, usuario: UsuarioActual):
    ticket = _obtener_ticket(db, ticket_id)
    if ticket.estado == Estado.cerrado:
        raise HTTPException(status.HTTP_409_CONFLICT, "El ticket está cerrado")

    datos = cambios.model_dump(exclude_unset=True)

    if "tecnico_id" in datos and datos["tecnico_id"] is not None:
        tecnico = db.get(Usuario, datos["tecnico_id"])
        if tecnico is None or tecnico.rol not in (Rol.tecnico, Rol.admin):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "El técnico no existe")

    acciones = {"estado": "cambio_estado", "prioridad": "cambio_prioridad", "tecnico_id": "asignacion"}
    for campo, valor in datos.items():
        anterior = getattr(ticket, campo)
        if anterior == valor:
            continue
        setattr(ticket, campo, valor)
        _registrar(
            db,
            ticket.id,
            usuario.id,
            acciones[campo],
            anterior=None if anterior is None else str(getattr(anterior, "value", anterior)),
            nuevo=None if valor is None else str(getattr(valor, "value", valor)),
        )

    if datos.get("estado") == Estado.cerrado:
        ticket.cerrado_en = datetime.now(timezone.utc)

    db.commit()
    db.refresh(ticket)
    return ticket


@router.post(
    "/{ticket_id}/comentarios",
    response_model=ComentarioLeer,
    status_code=status.HTTP_201_CREATED,
)
def comentar(ticket_id: int, datos: ComentarioCrear, db: DbSesion, usuario: UsuarioActual):
    _obtener_ticket(db, ticket_id)
    comentario = Comentario(ticket_id=ticket_id, autor_id=usuario.id, texto=datos.texto)
    db.add(comentario)
    db.commit()
    db.refresh(comentario)
    return comentario


@router.get("/{ticket_id}/historial", response_model=list[HistorialLeer])
def ver_historial(ticket_id: int, db: DbSesion, usuario: UsuarioActual):
    _obtener_ticket(db, ticket_id)
    consulta = select(Historial).where(Historial.ticket_id == ticket_id).order_by(Historial.fecha)
    return db.scalars(consulta).all()
