
import psycopg2

from database.connection import get_connection
from models.supplier import Supplier


class SupplierService:

    @staticmethod
    def tambah(nama, alamat, telepon):
        if not nama.strip():
            raise ValueError("Nama supplier wajib diisi")

        conn = get_connection()
        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO supplier (nama, alamat, telepon)
                    VALUES (%s, %s, %s)
                    RETURNING id_supplier
                """, (nama.strip(), alamat.strip(), telepon.strip()))

                hasil = cursor.fetchone()

            conn.commit()
            return hasil[0]

        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def tampil_semua():
        conn = get_connection()
        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT id_supplier, nama, alamat, telepon
                    FROM supplier
                    ORDER BY id_supplier DESC
                """)
                data = cursor.fetchall()

            return [Supplier(*baris) for baris in data]

        finally:
            conn.close()

    @staticmethod
    def ubah(id_supplier, nama, alamat, telepon):
        if not nama.strip():
            raise ValueError("Nama supplier wajib diisi")

        conn = get_connection()
        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE supplier
                    SET nama = %s, alamat = %s, telepon = %s
                    WHERE id_supplier = %s
                    RETURNING id_supplier
                """, (nama.strip(), alamat.strip(),
                      telepon.strip(), id_supplier))

                hasil = cursor.fetchone()

            conn.commit()

            if hasil is None:
                raise ValueError("Supplier tidak ditemukan")

            return True

        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def hapus(id_supplier):
        conn = get_connection()
        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM supplier
                    WHERE id_supplier = %s
                    RETURNING id_supplier
                """, (id_supplier,))

                hasil = cursor.fetchone()

            conn.commit()

            if hasil is None:
                raise ValueError("Supplier tidak ditemukan")

            return True

        except psycopg2.errors.ForeignKeyViolation as error:
            conn.rollback()
            raise ValueError(
                "Supplier tidak dapat dihapus karena masih digunakan."
            ) from error

        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def cari(keyword):
        conn = get_connection()
        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT id_supplier, nama, alamat, telepon
                    FROM supplier
                    WHERE nama ILIKE %s
                    ORDER BY nama
                """, (f"%{keyword.strip()}%",))

                data = cursor.fetchall()

            return [Supplier(*baris) for baris in data]

        finally:
            conn.close()
