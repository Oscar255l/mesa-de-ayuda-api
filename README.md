# Mesa de ayuda API

![CI](https://github.com/Oscar255l/mesa-de-ayuda-api/actions/workflows/ci.yml/badge.svg)

API REST para registrar y atender tickets de soporte técnico, con roles, permisos y bitácora de cambios.

## Tecnologías
Python 3.13 · FastAPI · SQLAlchemy 2 · Alembic · PostgreSQL 16 · Docker Compose · pytest · GitHub Actions

## Qué hace
- Login con correo y contraseña que entrega un token JWT.
- Tres roles con permisos distintos:
  - **Solicitante:** abre tickets y solo ve y comenta los suyos.
  - **Técnico:** ve todos los tickets y atiende los libres o los que tiene asignados.
  - **Administrador:** crea usuarios, puede todo y ve los reportes.
- Tickets con categoría (hardware, software, red, accesos), prioridad y estado (abierto, en progreso, resuelto, cerrado).
- Historial de cada cambio: quién cambió qué, de qué valor a cuál y cuándo.
- Comentarios en cada ticket.
- Reporte de tickets por estado y tiempo promedio de cierre.

## Cómo ejecutarlo
Necesitas Docker Desktop.

1. Copia `.env.example` a `.env` y cambia las contraseñas y la `SECRET_KEY`.
2. `docker compose up --build`
3. Abre http://localhost:8000/docs
4. (Opcional) Crea usuarios de demostración:
   `docker compose exec api python -m scripts.datos_demo`

## Endpoints

| Método y ruta | Quién puede | Qué hace |
|---|---|---|
| `POST /auth/login` | todos | devuelve un token JWT |
| `GET /usuarios/me` | con sesión | perfil del usuario actual |
| `POST /usuarios`, `GET /usuarios` | admin | crea y lista usuarios |
| `POST /tickets` | solicitante, admin | abre un ticket |
| `GET /tickets` | con sesión | lista con filtros y paginación (el solicitante solo ve los suyos) |
| `GET /tickets/{id}` | dueño, técnico, admin | detalle con comentarios |
| `PATCH /tickets/{id}` | técnico, admin | cambia estado, prioridad o técnico (queda en el historial) |
| `POST /tickets/{id}/comentarios` | dueño, técnico, admin | agrega un comentario |
| `GET /tickets/{id}/historial` | dueño, técnico, admin | bitácora de cambios |
| `GET /reportes/resumen` | admin | tickets por estado y horas promedio de cierre |

## Pruebas
23 pruebas automáticas con pytest cubren el login, cada permiso por rol, el historial y el reporte. Usan una base de datos aparte que se crea sola.

```bash
pytest -v
```

## Seguridad
- Contraseñas guardadas con hash **Argon2** (pwdlib), nunca en texto plano.
- Autenticación con **JWT** firmado (PyJWT) y vencimiento de 60 minutos.
- El login responde lo mismo si el correo no existe o la contraseña es incorrecta, y tarda lo mismo, para no revelar qué correos están registrados.
- Los secretos viven en `.env`, que no se sube al repositorio.
- La API corre en el contenedor con un usuario sin privilegios.
- En cada push, GitHub Actions corre las pruebas, **Bandit** (análisis del código) y **pip-audit** (vulnerabilidades conocidas en las dependencias).

## Capturas
_Próximamente: capturas de la documentación automática en `docs/capturas`._

## Lo que aprendí
- _Escríbelo tú, Oscar: qué te costó, qué resolviste y qué harías distinto._

## Licencia
MIT
