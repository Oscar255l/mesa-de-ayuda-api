"""Crea usuarios de prueba para usar la API en la semana 1.

Uso:  python -m scripts.datos_demo

TEMPORAL: todavía no hay login, así que la contraseña es un marcador.
En la semana 2 este script guardará contraseñas reales con hash.
"""

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Rol, Usuario

USUARIOS = [
    ("Ana Solicitante", "ana@ejemplo.com", Rol.solicitante),
    ("Tomás Técnico", "tomas@ejemplo.com", Rol.tecnico),
    ("Admin General", "admin@ejemplo.com", Rol.admin),
]


def main() -> None:
    with SessionLocal() as db:
        for nombre, correo, rol in USUARIOS:
            usuario = db.scalar(select(Usuario).where(Usuario.correo == correo))
            if usuario is None:
                usuario = Usuario(nombre=nombre, correo=correo, rol=rol, hash_contrasena="pendiente")
                db.add(usuario)
                db.flush()
            print(f"id={usuario.id:<3} {rol.value:<12} {correo}")
        db.commit()


if __name__ == "__main__":
    main()
