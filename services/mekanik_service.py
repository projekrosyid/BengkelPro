
import psycopg2

from database.connection import get_connection
from models.mekanik import Mekanik


class MekanikService:

    # Menambahkan mekanik
    @staticmethod
    def tambah(nama, keahlian, status="Aktif"):
        if not nama.strip():
            raise ValueError("Nama mekanik wajib diisi")

        if status not in ("Aktif", "Nonaktif"):
            raise ValueError("Status mekanik tidak valid")

        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO mekanik (nama, keahlian, status)
                    VALUES (%s, %s, %s)
                    RETURNING id_mekanik
                """, (nama.strip(), keahlian.strip(), status))

                hasil = cursor.fetchone()

            conn.commit()
            return hasil[0]

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # Menampilkan seluruh mekanik
    @staticmethod
    def tampil_semua():
        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT id_mekanik, nama, keahlian, status
                    FROM mekanik
                    ORDER BY id_mekanik DESC
                """)

                data = cursor.fetchall()

            return [
                Mekanik(*baris) for baris in data
            ]

        finally:
            conn.close()

    # Mengubah data mekanik
    @staticmethod
    def ubah(id_mekanik, nama, keahlian, status):
        if not nama.strip():
            raise ValueError("Nama mekanik wajib diisi")

        if status not in ("Aktif", "Nonaktif"):
            raise ValueError("Status mekanik tidak valid")

        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE mekanik
                    SET nama = %s,
                        keahlian = %s,
                        status = %s
                    WHERE id_mekanik = %s
                    RETURNING id_mekanik
                """, (nama.strip(), keahlian.strip(),
                      status, id_mekanik))

                hasil = cursor.fetchone()

            conn.commit()

            if hasil is None:
                raise ValueError("Mekanik tidak ditemukan")

            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # Menghapus mekanik
    @staticmethod
    def hapus(id_mekanik):
        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM mekanik
                    WHERE id_mekanik = %s
                    RETURNING id_mekanik
                """, (id_mekanik,))

                hasil = cursor.fetchone()

            conn.commit()

            if hasil is None:
                raise ValueError("Mekanik tidak ditemukan")

            return True

        except psycopg2.errors.ForeignKeyViolation as error:
            conn.rollback()
            raise ValueError(
                "Mekanik tidak dapat dihapus karena masih digunakan."
            ) from error

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # Mencari mekanik berdasarkan nama
    @staticmethod
    def cari(keyword):
        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT id_mekanik, nama, keahlian, status
                    FROM mekanik
                    WHERE nama ILIKE %s
                    ORDER BY nama ASC
                """, (f"%{keyword.strip()}%",))

                data = cursor.fetchall()

            return [
                Mekanik(*baris) for baris in data
            ]

        finally:
            conn.close()
