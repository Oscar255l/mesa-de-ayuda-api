"""Punto de entrada: crea la aplicación y registra los routers."""

from fastapi import FastAPI

from app.routers import auth, reportes, tickets, usuarios

app = FastAPI(
    title="Mesa de ayuda API",
    description="API REST para registrar y atender tickets de soporte técnico.",
    version="0.2.0",
)

app.include_router(auth.router)
app.include_router(usuarios.router)
app.include_router(tickets.router)
app.include_router(reportes.router)


@app.get("/", tags=["estado"])
def estado():
    return {"estado": "ok"}
