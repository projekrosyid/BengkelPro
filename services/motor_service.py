
import psycopg2

from database.connection import get_connection
from models.motor import Motor
from models.pelanggan import Pelanggan


class MotorService:

    # Menambahkan data motor
    @staticmethod
    def tambah(id_pelanggan, nomor_polisi, merek, tipe,
               tahun, kapasitas_cc, transmisi):

        if not nomor_polisi.strip():
            raise ValueError("Nomor polisi wajib diisi")

        if not merek.strip():
            raise ValueError("Merek motor wajib diisi")

        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO motor (
                        id_pelanggan, nomor_polisi, merek,
                        tipe, tahun, kapasitas_cc, transmisi
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id_motor
                """, (
                    id_pelanggan,
                    nomor_polisi.strip().upper(),
                    merek.strip(),
                    tipe.strip(),
                    tahun,
                    kapasitas_cc,
                    transmisi
                ))

                hasil = cursor.fetchone()

            conn.commit()
            return hasil[0]

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # Menampilkan seluruh data motor
    @staticmethod
    def tampil_semua():
        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        m.id_motor,
                        m.id_pelanggan,
                        m.nomor_polisi,
                        m.merek,
                        m.tipe,
                        m.tahun,
                        m.kapasitas_cc,
                        m.transmisi,
                        p.nama,
                        p.alamat,
                        p.telepon
                    FROM motor m
                    JOIN pelanggan p
                        ON p.id_pelanggan = m.id_pelanggan
                    ORDER BY m.id_motor DESC
                """)

                data = cursor.fetchall()

            return [MotorService._buat_objek(baris) for baris in data]

        finally:
            conn.close()

    # Mengubah data motor
    @staticmethod
    def ubah(
        id_motor,
        id_pelanggan,
        nomor_polisi,
        merek,
        tipe,
        tahun,
        kapasitas_cc,
        transmisi,
    ):
        conn = get_connection()

        if conn is None:
            raise ConnectionError("Koneksi database gagal.")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE motor
                    SET
                        id_pelanggan = %s,
                        nomor_polisi = %s,
                        merek = %s,
                        tipe = %s,
                        tahun = %s,
                        kapasitas_cc = %s,
                        transmisi = %s
                    WHERE id_motor = %s
                    RETURNING id_motor
                """, (
                    id_pelanggan,
                    nomor_polisi,
                    merek,
                    tipe,
                    tahun,
                    kapasitas_cc,
                    transmisi,
                    id_motor,
                ))

                hasil = cursor.fetchone()

                if hasil is None:
                    raise ValueError("Data motor tidak ditemukan.")

            conn.commit()
            return hasil[0]

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # Menghapus data motor
    @staticmethod
    def hapus(id_motor):
        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM motor
                    WHERE id_motor = %s
                    RETURNING id_motor
                """, (id_motor,))

                hasil = cursor.fetchone()

            conn.commit()

            if hasil is None:
                raise ValueError("Data motor tidak ditemukan")

            return True

        except psycopg2.errors.ForeignKeyViolation as error:
            conn.rollback()
            raise ValueError(
                "Motor tidak dapat dihapus karena masih digunakan."
            ) from error

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    # Mencari motor berdasarkan nomor polisi atau merek
    @staticmethod
    def cari(keyword):
        conn = get_connection()

        if conn is None:
            raise Exception("Koneksi database gagal")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        m.id_motor, m.id_pelanggan, m.nomor_polisi,
                        m.merek, m.tipe, m.tahun, m.kapasitas_cc, m.transmisi,
                        p.nama, p.alamat, p.telepon
                    FROM motor m
                    JOIN pelanggan p
                        ON p.id_pelanggan = m.id_pelanggan
                    WHERE m.nomor_polisi ILIKE %s
                       OR m.merek ILIKE %s
                    ORDER BY m.id_motor DESC
                """, (
                    f"%{keyword.strip()}%",
                    f"%{keyword.strip()}%"
                ))

                data = cursor.fetchall()

            return [MotorService._buat_objek(baris) for baris in data]

        finally:
            conn.close()

    @staticmethod
    def _buat_objek(baris):
        (
            id_motor,
            id_pelanggan,
            nomor_polisi,
            merek,
            tipe,
            tahun,
            kapasitas_cc,
            transmisi,
            nama_pelanggan,
            alamat_pelanggan,
            telepon_pelanggan,
        ) = baris

        pelanggan = Pelanggan(
            id_pelanggan,
            nama_pelanggan,
            alamat_pelanggan or "",
            telepon_pelanggan,
        )

        return Motor(
            id_motor,
            id_pelanggan,
            nomor_polisi,
            merek,
            tipe,
            tahun,
            kapasitas_cc,
            transmisi,
            pelanggan,
        )
