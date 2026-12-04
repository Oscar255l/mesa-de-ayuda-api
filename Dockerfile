FROM python:3.13-slim

# Sin archivos .pyc y con la salida de logs al instante
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Primero solo las dependencias: Docker las reutiliza si no cambian
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY alembic ./alembic
COPY alembic.ini .
COPY scripts ./scripts

# La API no corre como root dentro del contenedor
RUN useradd --create-home api
USER api

EXPOSE 8000

# Aplica las migraciones pendientes y arranca la API
CMD ["sh", "-c", "alembic upgrade head && fastapi run app/main.py --host 0.0.0.0 --port 8000"]
