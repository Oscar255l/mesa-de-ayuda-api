"""Punto de entrada: crea la aplicación y registra los routers."""

from fastapi import FastAPI

from app.routers import tickets

app = FastAPI(
    title="Mesa de ayuda API",
    description="API REST para registrar y atender tickets de soporte técnico.",
    version="0.1.0",
)

app.include_router(tickets.router)


@app.get("/", tags=["estado"])
def estado():
    return {"estado": "ok"}
