
from database.connection import get_connection
from decimal import Decimal
from datetime import datetime
from uuid import uuid4

from models.mekanik import Mekanik
from models.motor import Motor
from models.pelanggan import Pelanggan
from models.transaksi import (
    DetailLayanan,
    DetailSparepart,
    TransaksiServis,
)
from services.layanan_service import LayananService


class TransaksiService:

    @staticmethod
    def _parse_id(nilai, label):
        if isinstance(nilai, bool):
            raise ValueError(f"{label} harus berupa bilangan bulat.")

        try:
            angka = int(nilai)
        except (TypeError, ValueError):
            raise ValueError(f"{label} harus berupa bilangan bulat.")

        if angka <= 0:
            raise ValueError(f"{label} harus lebih dari nol.")

        return angka

    @staticmethod
    def _cek_koneksi():
        conn = get_connection()
        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database")
        return conn

    @staticmethod
    def _muat_model_transaksi(cursor, id_transaksi):
        cursor.execute("""
            SELECT
                id_transaksi,
                nomor_transaksi,
                nomor_antrean,
                tanggal,
                id_pelanggan,
                id_motor,
                id_mekanik,
                keluhan,
                hasil_pemeriksaan,
                hasil_pengerjaan,
                status
            FROM transaksi_servis
            WHERE id_transaksi = %s
            FOR UPDATE
        """, (id_transaksi,))

        baris = cursor.fetchone()
        if baris is None:
            raise ValueError("Transaksi tidak ditemukan")

        return TransaksiServis(*baris)

    @staticmethod
    def tambah(id_pelanggan, id_motor, keluhan, id_mekanik=None):
        if not keluhan or not keluhan.strip():
            raise ValueError("Keluhan tidak boleh kosong")

        id_pelanggan = TransaksiService._parse_id(
            id_pelanggan, "ID Pelanggan"
        )
        id_motor = TransaksiService._parse_id(id_motor, "ID Motor")

        if id_mekanik is not None:
            id_mekanik = TransaksiService._parse_id(
                id_mekanik, "ID Mekanik"
            )

        conn = TransaksiService._cek_koneksi()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT 1
                FROM pelanggan
                WHERE id_pelanggan = %s
            """, (id_pelanggan,))

            if cursor.fetchone() is None:
                raise ValueError(
                    f"Pelanggan dengan ID {id_pelanggan} tidak ditemukan."
                )

            cursor.execute("""
                SELECT id_pelanggan
                FROM motor
                WHERE id_motor = %s
            """, (id_motor,))

            motor_pelanggan = cursor.fetchone()

            if motor_pelanggan is None:
                raise ValueError(
                    f"Motor dengan ID {id_motor} tidak ditemukan."
                )

            if motor_pelanggan[0] != id_pelanggan:
                raise ValueError(
                    f"Motor dengan ID {id_motor} bukan milik "
                    f"Pelanggan dengan ID {id_pelanggan}."
                )

            cursor.execute(
                """
                SELECT pg_advisory_xact_lock(
                    1000000000000000000::bigint
                    + (%s::bigint)
                )
                """,
                (id_motor,),
            )

            cursor.execute(
                """
                SELECT pg_advisory_xact_lock(
                    2000000000000000000::bigint
                    + (
                        ('x' || substr(
                            md5(CURRENT_DATE::text),
                            1,
                            15
                        ))::bit(60)::bigint
                    )
                )
                """
            )

            cursor.execute("""
                SELECT 1
                FROM transaksi_servis
                WHERE id_motor = %s
                  AND status NOT IN ('Selesai', 'Lunas', 'Dibatalkan')
                LIMIT 1
            """, (id_motor,))

            if cursor.fetchone() is not None:
                raise ValueError(
                    "Motor masih memiliki transaksi servis aktif."
                )

            # Membuat nomor antrean berdasarkan antrean hari ini.
            cursor.execute("""
                SELECT COUNT(*)
                FROM transaksi_servis
                WHERE tanggal::date = CURRENT_DATE
            """)

            jumlah = cursor.fetchone()[0]
            nomor_antrean = f"A{jumlah + 1:03d}"

            # Nomor transaksi dibuat unik.
            nomor_transaksi = (
                f"TRX-{datetime.now():%Y%m%d}-{uuid4().hex[:8].upper()}"
            )

            cursor.execute("""
                INSERT INTO transaksi_servis (
                    nomor_transaksi,
                    nomor_antrean,
                    id_pelanggan,
                    id_motor,
                    id_mekanik,
                    keluhan,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, 'Menunggu')
                RETURNING id_transaksi, tanggal
            """, (
                nomor_transaksi,
                nomor_antrean,
                id_pelanggan,
                id_motor,
                id_mekanik,
                keluhan
            ))

            id_baru, tanggal_transaksi = cursor.fetchone()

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
                WHERE m.id_motor = %s
                  AND m.id_pelanggan = %s
            """, (id_motor, id_pelanggan))

            motor_row = cursor.fetchone()
            if motor_row is None:
                raise ValueError("Motor tidak sesuai dengan pelanggan.")

            pelanggan = Pelanggan(
                id_pelanggan,
                motor_row[8],
                motor_row[9] or "",
                motor_row[10],
            )
            motor = Motor(
                motor_row[0],
                motor_row[1],
                motor_row[2],
                motor_row[3],
                motor_row[4],
                motor_row[5],
                motor_row[6],
                motor_row[7],
                pelanggan,
            )

            mekanik = None
            if id_mekanik is not None:
                cursor.execute("""
                    SELECT id_mekanik, nama, keahlian, status
                    FROM mekanik
                    WHERE id_mekanik = %s
                """, (id_mekanik,))

                mekanik_row = cursor.fetchone()
                if mekanik_row is None:
                    raise ValueError("Mekanik tidak ditemukan.")

                if mekanik_row[3] != "Aktif":
                    raise ValueError(
                        "Mekanik berstatus Nonaktif tidak dapat ditetapkan."
                    )

                mekanik = Mekanik(*mekanik_row)

            transaksi = TransaksiServis(
                id_baru,
                nomor_transaksi,
                nomor_antrean,
                tanggal_transaksi,
                id_pelanggan,
                id_motor,
                id_mekanik,
                keluhan,
                status="Menunggu",
                motor=motor,
                mekanik=mekanik,
            )

            conn.commit()

            return {
                "id_transaksi": transaksi.id_transaksi,
                "nomor_transaksi": transaksi.nomor_transaksi,
                "nomor_antrean": transaksi.nomor_antrean,
            }

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def tambah_detail_layanan(
        id_transaksi, id_layanan, jumlah=1
    ):
        if jumlah <= 0:
            raise ValueError("Jumlah layanan harus lebih dari nol")

        conn = TransaksiService._cek_koneksi()

        try:
            cursor = conn.cursor()

            transaksi = TransaksiService._muat_model_transaksi(
                cursor, id_transaksi
            )

            if transaksi.status != "Dalam Pengerjaan":
                raise ValueError(
                    "Layanan hanya dapat ditambahkan saat pengerjaan"
                )

            cursor.execute("""
                SELECT id_layanan, nama, jenis, biaya_dasar, deskripsi
                FROM layanan_servis
                WHERE id_layanan = %s
            """, (id_layanan,))

            layanan = cursor.fetchone()

            if layanan is None:
                raise ValueError("Layanan servis tidak ditemukan")

            jenis_layanan = layanan[2]

            cursor.execute("""
                SELECT l.jenis
                FROM detail_layanan dl
                JOIN layanan_servis l
                    ON l.id_layanan = dl.id_layanan
                WHERE dl.id_transaksi = %s
            """, (id_transaksi,))

            jenis_sudah_ada = [
                baris[0] for baris in cursor.fetchall()
            ]

            cursor.execute("""
                SELECT 1
                FROM detail_sparepart
                WHERE id_transaksi = %s
                LIMIT 1
            """, (id_transaksi,))

            memiliki_sparepart = cursor.fetchone() is not None

            if jenis_layanan == "PemeriksaanSaja":
                if jenis_sudah_ada or memiliki_sparepart:
                    raise ValueError(
                        "Pemeriksaan Saja tidak dapat digabung dengan "
                        "layanan berbayar atau sparepart."
                    )
            elif "PemeriksaanSaja" in jenis_sudah_ada:
                raise ValueError(
                    "Layanan berbayar tidak dapat ditambahkan setelah "
                    "Pemeriksaan Saja."
                )

            layanan_obj = LayananService._buat_objek(layanan)
            harga = layanan_obj.hitung_biaya()

            subtotal = harga * jumlah

            cursor.execute("""
                INSERT INTO detail_layanan (
                    id_transaksi,
                    id_layanan,
                    jumlah,
                    harga_saat_transaksi,
                    subtotal
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id_detail
            """, (
                id_transaksi,
                id_layanan,
                jumlah,
                harga,
                subtotal
            ))

            id_detail = cursor.fetchone()[0]
            detail = DetailLayanan(
                id_detail,
                id_transaksi,
                id_layanan,
                jumlah,
                harga,
            )
            transaksi.tambah_detail_layanan(detail)

            conn.commit()
            return detail.subtotal

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def tambah_detail_sparepart(
        id_transaksi, id_sparepart, jumlah
    ):
        if jumlah <= 0:
            raise ValueError("Jumlah sparepart harus lebih dari nol")

        conn = TransaksiService._cek_koneksi()

        try:
            cursor = conn.cursor()

            transaksi = TransaksiService._muat_model_transaksi(
                cursor, id_transaksi
            )

            if transaksi.status != "Dalam Pengerjaan":
                raise ValueError(
                    "Sparepart hanya dapat digunakan saat pengerjaan"
                )

            cursor.execute("""
                SELECT 1
                FROM detail_layanan dl
                JOIN layanan_servis l
                    ON l.id_layanan = dl.id_layanan
                WHERE dl.id_transaksi = %s
                  AND l.jenis = 'PemeriksaanSaja'
                LIMIT 1
            """, (id_transaksi,))

            if cursor.fetchone() is not None:
                raise ValueError(
                    "Sparepart tidak dapat ditambahkan setelah "
                    "Pemeriksaan Saja."
                )

            # Mengunci data sparepart selama proses transaksi.
            cursor.execute("""
                SELECT harga, stok
                FROM sparepart
                WHERE id_sparepart = %s
                FOR UPDATE
            """, (id_sparepart,))

            sparepart = cursor.fetchone()

            if sparepart is None:
                raise ValueError("Sparepart tidak ditemukan")

            harga, stok = sparepart

            if stok < jumlah:
                raise ValueError("Stok sparepart tidak mencukupi")

            harga = Decimal(str(harga))
            subtotal = harga * jumlah

            # Mengurangi stok dalam transaksi database yang sama.
            cursor.execute("""
                UPDATE sparepart
                SET stok = stok - %s
                WHERE id_sparepart = %s
                  AND stok >= %s
            """, (jumlah, id_sparepart, jumlah))

            if cursor.rowcount == 0:
                raise ValueError("Gagal mengurangi stok sparepart")

            cursor.execute("""
                INSERT INTO detail_sparepart (
                    id_transaksi,
                    id_sparepart,
                    jumlah,
                    harga_saat_transaksi,
                    subtotal
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id_detail
            """, (
                id_transaksi,
                id_sparepart,
                jumlah,
                harga,
                subtotal
            ))

            id_detail = cursor.fetchone()[0]
            detail = DetailSparepart(
                id_detail,
                id_transaksi,
                id_sparepart,
                jumlah,
                harga,
            )
            transaksi.tambah_detail_sparepart(detail)

            conn.commit()
            return detail.subtotal

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def ubah_status(id_transaksi, status_baru):
        conn = TransaksiService._cek_koneksi()

        try:
            cursor = conn.cursor()

            transaksi = TransaksiService._muat_model_transaksi(
                cursor, id_transaksi
            )

            transaksi.ubah_status(status_baru)

            # Status Lunas akan diatur oleh proses pembayaran.
            if status_baru == "Lunas":
                raise ValueError(
                    "Status Lunas hanya dapat diatur melalui pembayaran"
                )

            if status_baru == "Selesai":
                cursor.execute("""
                    SELECT
                        EXISTS (
                            SELECT 1
                            FROM detail_layanan
                            WHERE id_transaksi = %s
                        )
                        OR EXISTS (
                            SELECT 1
                            FROM detail_sparepart
                            WHERE id_transaksi = %s
                        )
                """, (id_transaksi, id_transaksi))

                if not cursor.fetchone()[0]:
                    raise ValueError(
                        "Transaksi tidak dapat diselesaikan tanpa "
                        "detail layanan atau detail sparepart."
                    )

            cursor.execute("""
                UPDATE transaksi_servis
                SET status = %s
                WHERE id_transaksi = %s
            """, (status_baru, id_transaksi))

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def catat_pemeriksaan(id_transaksi, hasil):
        if not hasil or not hasil.strip():
            raise ValueError("Hasil pemeriksaan tidak boleh kosong")

        conn = TransaksiService._cek_koneksi()

        try:
            cursor = conn.cursor()

            transaksi = TransaksiService._muat_model_transaksi(
                cursor, id_transaksi
            )
            transaksi.catat_pemeriksaan(hasil)

            cursor.execute("""
                UPDATE transaksi_servis
                SET hasil_pemeriksaan = %s
                WHERE id_transaksi = %s
            """, (hasil, id_transaksi))

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def catat_pemeriksaan_dan_menunggu_persetujuan(
        id_transaksi, hasil
    ):
        if not hasil or not hasil.strip():
            raise ValueError("Hasil pemeriksaan tidak boleh kosong")

        conn = TransaksiService._cek_koneksi()

        try:
            cursor = conn.cursor()

            transaksi = TransaksiService._muat_model_transaksi(
                cursor, id_transaksi
            )
            transaksi.catat_pemeriksaan(hasil)
            transaksi.ubah_status("Menunggu Persetujuan")

            cursor.execute("""
                UPDATE transaksi_servis
                SET
                    hasil_pemeriksaan = %s,
                    status = 'Menunggu Persetujuan'
                WHERE id_transaksi = %s
            """, (hasil, id_transaksi))

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def catat_pengerjaan(id_transaksi, hasil):
        if not hasil or not hasil.strip():
            raise ValueError("Hasil pengerjaan tidak boleh kosong")

        conn = TransaksiService._cek_koneksi()

        try:
            cursor = conn.cursor()

            transaksi = TransaksiService._muat_model_transaksi(
                cursor, id_transaksi
            )
            transaksi.catat_pengerjaan(hasil)

            cursor.execute("""
                UPDATE transaksi_servis
                SET hasil_pengerjaan = %s
                WHERE id_transaksi = %s
            """, (hasil, id_transaksi))

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def tampil_semua():
        conn = TransaksiService._cek_koneksi()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    t.id_transaksi,
                    t.nomor_transaksi,
                    t.nomor_antrean,
                    t.tanggal,
                    p.nama AS nama_pelanggan,
                    m.nomor_polisi,
                    mk.nama AS nama_mekanik,
                    t.keluhan,
                    t.hasil_pemeriksaan,
                    t.hasil_pengerjaan,
                    t.status
                FROM transaksi_servis t
                JOIN pelanggan p
                    ON t.id_pelanggan = p.id_pelanggan
                JOIN motor m
                    ON t.id_motor = m.id_motor
                LEFT JOIN mekanik mk
                    ON t.id_mekanik = mk.id_mekanik
                ORDER BY t.tanggal DESC
            """)

            kolom = [desc[0] for desc in cursor.description]

            return [
                dict(zip(kolom, baris))
                for baris in cursor.fetchall()
            ]

        finally:
            conn.close()

    @staticmethod
    def tampil_detail(id_transaksi):
        conn = TransaksiService._cek_koneksi()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    'Layanan' AS jenis,
                    ls.nama,
                    dl.jumlah,
                    dl.harga_saat_transaksi,
                    dl.subtotal
                FROM detail_layanan dl
                JOIN layanan_servis ls
                    ON dl.id_layanan = ls.id_layanan
                WHERE dl.id_transaksi = %s

                UNION ALL

                SELECT
                    'Sparepart' AS jenis,
                    sp.nama,
                    ds.jumlah,
                    ds.harga_saat_transaksi,
                    ds.subtotal
                FROM detail_sparepart ds
                JOIN sparepart sp
                    ON ds.id_sparepart = sp.id_sparepart
                WHERE ds.id_transaksi = %s

                ORDER BY jenis, nama
            """, (id_transaksi, id_transaksi))

            kolom = [desc[0] for desc in cursor.description]

            return [
                dict(zip(kolom, baris))
                for baris in cursor.fetchall()
            ]

        finally:
            conn.close()
