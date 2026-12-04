"""Reportes para el administrador."""

from fastapi import APIRouter
from sqlalchemy import func, select

from app.deps import DbSesion, SoloAdmin
from app.models import Estado, Ticket
from app.schemas import ReporteResumen

router = APIRouter(prefix="/reportes", tags=["reportes"])


@router.get("/resumen", response_model=ReporteResumen)
def resumen(db: DbSesion, admin: SoloAdmin):
    # Cuántos tickets hay en cada estado (los que no tienen ninguno quedan en 0)
    por_estado = {estado.value: 0 for estado in Estado}
    for estado, cantidad in db.execute(select(Ticket.estado, func.count()).group_by(Ticket.estado)):
        por_estado[estado.value] = cantidad

    # Promedio de (cerrado_en - creado_en) en segundos, solo de los tickets cerrados
    segundos = db.scalar(
        select(func.avg(func.extract("epoch", Ticket.cerrado_en - Ticket.creado_en))).where(
            Ticket.cerrado_en.is_not(None)
        )
    )
    return ReporteResumen(
        total=sum(por_estado.values()),
        por_estado=por_estado,
        horas_promedio_cierre=None if segundos is None else round(float(segundos) / 3600, 2),
    )
