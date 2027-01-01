
import psycopg2

from database.connection import get_connection
from models.layanan import (
    PemeriksaanSaja,
    ServisBesar,
    ServisRingan,
    TuneUp,
)


class LayananService:
    KELAS_LAYANAN = {
        "ServisRingan": ServisRingan,
        "TuneUp": TuneUp,
        "ServisBesar": ServisBesar,
        "PemeriksaanSaja": PemeriksaanSaja,
    }

    @staticmethod
    def _buat_objek(baris):
        id_layanan, nama, jenis, biaya_dasar, deskripsi = baris

        kelas = LayananService.KELAS_LAYANAN.get(jenis)

        if kelas is None:
            raise ValueError("Jenis layanan tidak dikenal")

        return kelas(
            id_layanan,
            nama,
            jenis,
            biaya_dasar,
            deskripsi
        )

    @staticmethod
    def tambah(nama, jenis, biaya_dasar, deskripsi=""):
        if not nama.strip():
            raise ValueError("Nama layanan tidak boleh kosong")

        if jenis not in LayananService.KELAS_LAYANAN:
            raise ValueError("Jenis layanan tidak valid")

        if biaya_dasar < 0:
            raise ValueError("Biaya tidak boleh negatif")

        if jenis == "PemeriksaanSaja" and biaya_dasar != 0:
            raise ValueError(
                "Layanan Pemeriksaan Saja harus memiliki tarif Rp0."
            )

        conn = get_connection()
        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database")

        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO layanan_servis
                    (nama, jenis, biaya_dasar, deskripsi)
                VALUES (%s, %s, %s, %s)
                RETURNING id_layanan
            """, (nama, jenis, biaya_dasar, deskripsi))

            id_baru = cursor.fetchone()[0]
            conn.commit()
            return id_baru

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def tampil_semua():
        conn = get_connection()
        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database")

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_layanan, nama, jenis, biaya_dasar, deskripsi
                FROM layanan_servis
                ORDER BY id_layanan
            """)

            return [
                LayananService._buat_objek(baris)
                for baris in cursor.fetchall()
            ]

        finally:
            conn.close()

    @staticmethod
    def ambil_by_id(id_layanan):
        conn = get_connection()
        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database")

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_layanan, nama, jenis, biaya_dasar, deskripsi
                FROM layanan_servis
                WHERE id_layanan = %s
            """, (id_layanan,))

            baris = cursor.fetchone()

            if baris is None:
                raise ValueError("Layanan tidak ditemukan")

            return LayananService._buat_objek(baris)

        finally:
            conn.close()

    @staticmethod
    def ubah(id_layanan, nama, jenis, biaya_dasar, deskripsi=""):
        if not nama.strip():
            raise ValueError("Nama layanan tidak boleh kosong")

        if jenis not in LayananService.KELAS_LAYANAN:
            raise ValueError("Jenis layanan tidak valid")

        if biaya_dasar < 0:
            raise ValueError("Biaya tidak boleh negatif")

        if jenis == "PemeriksaanSaja" and biaya_dasar != 0:
            raise ValueError(
                "Layanan Pemeriksaan Saja harus memiliki tarif Rp0."
            )

        conn = get_connection()
        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database")

        try:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE layanan_servis
                SET nama = %s,
                    jenis = %s,
                    biaya_dasar = %s,
                    deskripsi = %s
                WHERE id_layanan = %s
                RETURNING id_layanan
            """, (nama, jenis, biaya_dasar, deskripsi, id_layanan))

            if cursor.fetchone() is None:
                raise ValueError("Layanan tidak ditemukan")

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def hapus(id_layanan):
        conn = get_connection()
        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database")

        try:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM layanan_servis
                WHERE id_layanan = %s
                RETURNING id_layanan
            """, (id_layanan,))

            if cursor.fetchone() is None:
                raise ValueError("Layanan tidak ditemukan")

            conn.commit()

        except psycopg2.errors.ForeignKeyViolation as error:
            conn.rollback()
            raise ValueError(
                "Layanan tidak dapat dihapus karena masih digunakan."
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
            raise ConnectionError("Tidak dapat terhubung ke database")

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_layanan, nama, jenis, biaya_dasar, deskripsi
                FROM layanan_servis
                WHERE nama ILIKE %s OR jenis ILIKE %s
                ORDER BY id_layanan
            """, (f"%{keyword}%", f"%{keyword}%"))

            return [
                LayananService._buat_objek(baris)
                for baris in cursor.fetchall()
            ]

        finally:
            conn.close()
