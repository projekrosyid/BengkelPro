import os

DB_CONFIG = {
    "host": os.getenv("BENGKELPRO_DB_HOST", "localhost"),
    "database": os.getenv("BENGKELPRO_DB_NAME", "bengkelpro_db"),
    "user": os.getenv("BENGKELPRO_DB_USER", "postgres"),
    "password": os.getenv("BENGKELPRO_DB_PASSWORD", "12345"),
    "port": os.getenv("BENGKELPRO_DB_PORT", "5433"),
}
