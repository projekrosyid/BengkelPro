
from pathlib import Path

from database.connection import get_connection


def initialize_database():
    connection = get_connection()

    if connection is None:
        print("Database tidak dapat diakses.")
        return

    try:
        schema_path = Path(__file__).with_name("schema.sql")
        sql_script = schema_path.read_text(encoding="utf-8")

        with connection.cursor() as cursor:
            cursor.execute(sql_script)

        connection.commit()
        print("Struktur database BengkelPro berhasil dibuat!")

    except Exception as error:
        connection.rollback()
        print("Gagal membuat tabel:", error)

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
