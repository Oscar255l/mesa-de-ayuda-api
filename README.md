# Mesa de ayuda API

![CI](https://github.com/Oscar255l/mesa-de-ayuda-api/actions/workflows/ci.yml/badge.svg)

API REST para registrar y atender tickets de soporte técnico, con roles, permisos y bitácora de cambios.

**Interfaz web:** la página en React que usa esta API está en [mesa-de-ayuda-web](https://github.com/Oscar255l/mesa-de-ayuda-web).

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
Necesitas Docker Desktop. El `docker-compose.yml` también levanta la web, así que clona los dos repositorios en la misma carpeta:

```
git clone https://github.com/Oscar255l/mesa-de-ayuda-api.git
git clone https://github.com/Oscar255l/mesa-de-ayuda-web.git
cd mesa-de-ayuda-api
```

1. Copia `.env.example` a `.env` y cambia las contraseñas y la `SECRET_KEY`.
2. `docker compose up --build` (si solo quieres la API, sin la web: `docker compose up --build db api`)
3. Abre http://localhost:8000/docs para la API y http://localhost:8080 para la web.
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

## Modelo de datos

```mermaid
erDiagram
    USUARIOS ||--o{ TICKETS : "abre (solicitante)"
    USUARIOS ||--o{ TICKETS : "atiende (técnico)"
    TICKETS ||--o{ COMENTARIOS : tiene
    TICKETS ||--o{ HISTORIAL : registra
    USUARIOS ||--o{ COMENTARIOS : escribe
    USUARIOS ||--o{ HISTORIAL : "hace el cambio"

    USUARIOS {
        int id PK
        string nombre
        string correo UK
        string hash_contrasena
        enum rol "solicitante, tecnico, admin"
        bool activo
        datetime creado_en
    }
    TICKETS {
        int id PK
        string titulo
        text descripcion
        enum categoria "hardware, software, red, accesos"
        enum prioridad "baja, media, alta"
        enum estado "abierto, en_progreso, resuelto, cerrado"
        int solicitante_id FK
        int tecnico_id FK
        datetime creado_en
        datetime actualizado_en
        datetime cerrado_en
    }
    COMENTARIOS {
        int id PK
        int ticket_id FK
        int autor_id FK
        text texto
        datetime creado_en
    }
    HISTORIAL {
        int id PK
        int ticket_id FK
        int usuario_id FK
        string accion
        string valor_anterior
        string valor_nuevo
        datetime fecha
    }
```

## Capturas

**Documentación automática (Swagger) con todos los endpoints**
![Endpoints en /docs](docs/capturas/01-endpoints.png)

**Login con el botón Authorize**
![Login con Authorize](docs/capturas/02-login.png)

**Historial de un ticket: quién cambió qué y cuándo**
![Historial de un ticket](docs/capturas/03-historial.png)

**GitHub Actions en verde: pruebas, Bandit y pip-audit**
![CI en verde](docs/capturas/04-ci.png)

## Lo que aprendí
- **Fijar versiones no basta si solo fijas las tuyas.** En mi equipo las pruebas pasaban, pero en GitHub Actions fallaron las 23 porque se instaló una versión nueva de OpenTelemetry que era incompatible.Lo encontré leyendo el error y con ayuda de IA, lo reproduje en un entorno limpio y lo resolví fijando la versión que funciona. Por eso la CI vale la pena ya que detectó el problema antes de que llegara a un servidor.
- **Los permisos van en el servidor y no en la interfaz.** Cada endpoint revisa el rol del token, un solicitante no ve tickets ajenos aunque cambie el número en la URL y tambien un técnico no puede tomar el ticket de otro técnico.
- **Las contraseñas no se guardan, se guarda su hash.** Usé Argon2 que hoy es recomendado por OWASP y FastAPI. Además el login responde y tarda lo mismo si el correo no existe lo cual es util para no revelar qué cuentas están registradas.
- **Una bitácora hace confiable el sistema.** Cada cambio de estado, prioridad o técnico queda con quién, cuándo y de qué valor a cuál, igual que en una mesa de ayuda real.
- **Las pruebas necesitan su propia base de datos.** Usé una base aparte y cada prueba se deshace al terminar, así no dependen entre sí ni tocan mis datos.
- **Detalles de Windows y Docker:** el puerto 5432 ya lo usaba mi PostgreSQL local por lo que el de Docker va en el 5433. También aprendí sobre los finales de línea LF y CRLF y a fijarlos con `.gitattributes`.

## Licencia
MIT
