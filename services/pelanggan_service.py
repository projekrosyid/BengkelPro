
import psycopg2

from database.connection import get_connection
from models.pelanggan import Pelanggan


class PelangganService:

    # Menambahkan pelanggan
    @staticmethod
    def tambah(nama, alamat, telepon):
        if not nama.strip():
            raise ValueError("Nama pelanggan wajib diisi")

        if not telepon.strip():
            raise ValueError("Nomor telepon wajib diisi")

        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO pelanggan (nama, alamat, telepon)
                    VALUES (%s, %s, %s)
                    RETURNING id_pelanggan
                """, (nama.strip(), alamat.strip(), telepon.strip()))

                hasil = cursor.fetchone()

            conn.commit()
            return hasil[0]

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # Mengambil seluruh data pelanggan
    @staticmethod
    def tampil_semua():
        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT id_pelanggan, nama, alamat, telepon
                    FROM pelanggan
                    ORDER BY id_pelanggan DESC
                """)

                data = cursor.fetchall()

            return [
                Pelanggan(id, nama, alamat or "", telepon)
                for id, nama, alamat, telepon in data
            ]

        finally:
            conn.close()

    # Mengubah data pelanggan
    @staticmethod
    def ubah(id_pelanggan, nama, alamat, telepon):
        if not nama.strip():
            raise ValueError("Nama pelanggan wajib diisi")

        if not telepon.strip():
            raise ValueError("Nomor telepon wajib diisi")

        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE pelanggan
                    SET nama = %s, alamat = %s, telepon = %s
                    WHERE id_pelanggan = %s
                    RETURNING id_pelanggan
                """, (
                    nama.strip(),
                    alamat.strip(),
                    telepon.strip(),
                    id_pelanggan
                ))

                hasil = cursor.fetchone()

            conn.commit()

            if hasil is None:
                raise ValueError("Pelanggan tidak ditemukan")

            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # Menghapus data pelanggan
    @staticmethod
    def hapus(id_pelanggan):
        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM pelanggan
                    WHERE id_pelanggan = %s
                    RETURNING id_pelanggan
                """, (id_pelanggan,))

                hasil = cursor.fetchone()

            conn.commit()

            if hasil is None:
                raise ValueError("Pelanggan tidak ditemukan")

            return True

        except psycopg2.errors.ForeignKeyViolation as error:
            conn.rollback()
            raise ValueError(
                "Pelanggan tidak dapat dihapus karena masih digunakan."
            ) from error

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # Mencari pelanggan berdasarkan nama
    @staticmethod
    def cari(keyword):
        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT id_pelanggan, nama, alamat, telepon
                    FROM pelanggan
                    WHERE nama ILIKE %s
                    ORDER BY nama ASC
                """, (f"%{keyword.strip()}%",))

                data = cursor.fetchall()

            return [
                Pelanggan(id, nama, alamat or "", telepon)
                for id, nama, alamat, telepon in data
            ]

        finally:
            conn.close()
