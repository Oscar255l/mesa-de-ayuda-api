"""Punto de entrada: crea la aplicación y registra los routers."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import auth, reportes, tickets, usuarios

app = FastAPI(
    title="Mesa de ayuda API",
    description="API REST para registrar y atender tickets de soporte técnico.",
    version="1.0.0",
)

# CORS: el navegador bloquea las llamadas de una página (localhost:5173) a otra
# dirección (localhost:8000) salvo que la API diga explícitamente que lo permite.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origenes_cors,
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router)
app.include_router(usuarios.router)
app.include_router(tickets.router)
app.include_router(reportes.router)


@app.get("/", tags=["estado"])
def estado():
    return {"estado": "ok"}
