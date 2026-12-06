"""Application settings, read from environment variables."""
import os

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
PORT = int(os.getenv("PORT", "8000"))

DATABASE = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "dbname": os.getenv("DB_NAME", "tasks"),
    "user": os.getenv("DB_USER", "tasks_user"),
    "password": os.getenv("DB_PASSWORD", ""),
    "connect_timeout": 5,
}

# How long the app waits for the database at startup
DB_CONNECT_RETRIES = int(os.getenv("DB_CONNECT_RETRIES", "15"))
DB_CONNECT_DELAY = float(os.getenv("DB_CONNECT_DELAY", "2"))
