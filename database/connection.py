
import psycopg2
from config import DB_CONFIG


def get_connection():
    try:
        connection = psycopg2.connect(**DB_CONFIG)
        return connection

    except psycopg2.Error:
        return None


if __name__ == "__main__":
    conn = get_connection()

    if conn:
        print("Berhasil terhubung ke PostgreSQL!")
        conn.close()
