"""Configuración de la aplicación, leída del archivo .env."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # extra="ignore": el .env también trae variables de Docker (POSTGRES_*) que la API no usa
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str

    # Clave para firmar los tokens JWT. Larga, aleatoria y nunca en GitHub.
    secret_key: str = Field(min_length=32)
    algoritmo_jwt: str = "HS256"
    minutos_token: int = 60

    # Páginas web que pueden llamar a la API desde el navegador (CORS).
    # Por defecto, la web de React en desarrollo (Vite usa el puerto 5173).
    origenes_cors: list[str] = ["http://localhost:5173"]


settings = Settings()
