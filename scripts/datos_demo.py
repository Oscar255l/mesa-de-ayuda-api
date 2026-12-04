"""Crea (o actualiza) los usuarios de prueba con una contraseña de demostración.

Uso:  python -m scripts.datos_demo

Solo para tu entorno local: no uses esta contraseña en ningún servidor real.
"""

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Rol, Usuario
from app.security import hashear_contrasena

CONTRASENA_DEMO = "Demo12345!"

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
                usuario = Usuario(nombre=nombre, correo=correo, rol=rol)
                db.add(usuario)
            usuario.hash_contrasena = hashear_contrasena(CONTRASENA_DEMO)
            db.flush()
            print(f"id={usuario.id:<3} {rol.value:<12} {correo}")
        db.commit()
    print(f"\nContraseña de todos: {CONTRASENA_DEMO}")


if __name__ == "__main__":
    main()
