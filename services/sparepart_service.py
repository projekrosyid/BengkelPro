
import psycopg2

from database.connection import get_connection
from models.sparepart import Sparepart


class SparepartService:

    @staticmethod
    def tambah(id_supplier, nama, harga, stok):
        if not nama.strip():
            raise ValueError("Nama sparepart wajib diisi")

        if harga < 0 or stok < 0:
            raise ValueError("Harga dan stok tidak boleh negatif")

        conn = get_connection()
        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO sparepart
                        (id_supplier, nama, harga, stok)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id_sparepart
                """, (id_supplier, nama.strip(), harga, stok))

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
                    SELECT id_sparepart, id_supplier, nama, harga, stok
                    FROM sparepart
                    ORDER BY id_sparepart DESC
                """)
                data = cursor.fetchall()

            return [
                Sparepart(id_sparepart, id_supplier, nama, harga, stok)
                for id_sparepart, id_supplier, nama, harga, stok in data
            ]

        finally:
            conn.close()

    @staticmethod
    def ubah(id_sparepart, id_supplier, nama, harga, stok):
        if not nama.strip():
            raise ValueError("Nama sparepart wajib diisi")

        if harga < 0 or stok < 0:
            raise ValueError("Harga dan stok tidak boleh negatif")

        conn = get_connection()
        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE sparepart
                    SET id_supplier = %s,
                        nama = %s,
                        harga = %s,
                        stok = %s
                    WHERE id_sparepart = %s
                    RETURNING id_sparepart
                """, (id_supplier, nama.strip(), harga,
                      stok, id_sparepart))

                hasil = cursor.fetchone()

            conn.commit()

            if hasil is None:
                raise ValueError("Sparepart tidak ditemukan")

            return True

        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    @staticmethod
    def hapus(id_sparepart):
        conn = get_connection()
        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM sparepart
                    WHERE id_sparepart = %s
                    RETURNING id_sparepart
                """, (id_sparepart,))

                hasil = cursor.fetchone()

            conn.commit()

            if hasil is None:
                raise ValueError("Sparepart tidak ditemukan")

            return True

        except psycopg2.errors.ForeignKeyViolation as error:
            conn.rollback()
            raise ValueError(
                "Sparepart tidak dapat dihapus karena masih digunakan."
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
                    SELECT id_sparepart, id_supplier, nama, harga, stok
                    FROM sparepart
                    WHERE nama ILIKE %s
                    ORDER BY nama
                """, (f"%{keyword.strip()}%",))

                data = cursor.fetchall()

            return [
                Sparepart(id_sparepart, id_supplier, nama, harga, stok)
                for id_sparepart, id_supplier, nama, harga, stok in data
            ]

        finally:
            conn.close()
