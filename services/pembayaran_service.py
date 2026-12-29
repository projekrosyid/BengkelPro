
from database.connection import get_connection
from decimal import Decimal
from models.pembayaran import Pembayaran


class PembayaranService:

    @staticmethod
    def hitung_tagihan(id_transaksi):
        conn = get_connection()

        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database")

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT status
                FROM transaksi_servis
                WHERE id_transaksi = %s
            """, (id_transaksi,))

            transaksi = cursor.fetchone()

            if transaksi is None:
                raise ValueError("Transaksi tidak ditemukan")

            if transaksi[0] != "Selesai":
                raise ValueError(
                    "Tagihan hanya dapat dihitung setelah servis selesai."
                )

            cursor.execute("""
                SELECT
                    COALESCE(
                        (SELECT SUM(subtotal)
                         FROM detail_layanan
                         WHERE id_transaksi = %s),
                        0
                    ),
                    COALESCE(
                        (SELECT SUM(subtotal)
                         FROM detail_sparepart
                         WHERE id_transaksi = %s),
                        0
                    )
            """, (id_transaksi, id_transaksi))

            biaya_layanan, biaya_sparepart = cursor.fetchone()

            biaya_layanan = Decimal(str(biaya_layanan))
            biaya_sparepart = Decimal(str(biaya_sparepart))

            total = biaya_layanan + biaya_sparepart

            return {
                "biaya_layanan": biaya_layanan,
                "biaya_sparepart": biaya_sparepart,
                "total_tagihan": total
            }

        finally:
            conn.close()

    @staticmethod
    def bayar(id_transaksi, nominal_bayar):
        nominal_bayar = Decimal(str(nominal_bayar))

        if nominal_bayar <= 0:
            raise ValueError("Nominal pembayaran harus lebih dari nol")

        conn = get_connection()

        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database")

        try:
            cursor = conn.cursor()

            # Mengunci transaksi agar tidak dibayar bersamaan.
            cursor.execute("""
                SELECT status
                FROM transaksi_servis
                WHERE id_transaksi = %s
                FOR UPDATE
            """, (id_transaksi,))

            transaksi = cursor.fetchone()

            if transaksi is None:
                raise ValueError("Transaksi tidak ditemukan")

            if transaksi[0] != "Selesai":
                raise ValueError(
                    "Pembayaran hanya dapat dilakukan "
                    "setelah servis selesai"
                )

            # Memastikan transaksi belum pernah dibayar.
            cursor.execute("""
                SELECT id_pembayaran
                FROM pembayaran
                WHERE id_transaksi = %s
            """, (id_transaksi,))

            if cursor.fetchone() is not None:
                raise ValueError("Transaksi sudah memiliki pembayaran")

            # Menghitung tagihan langsung dari database.
            cursor.execute("""
                SELECT
                    COALESCE(
                        (SELECT SUM(subtotal)
                         FROM detail_layanan
                         WHERE id_transaksi = %s),
                        0
                    )
                    +
                    COALESCE(
                        (SELECT SUM(subtotal)
                         FROM detail_sparepart
                         WHERE id_transaksi = %s),
                        0
                    )
            """, (id_transaksi, id_transaksi))

            total_tagihan = Decimal(str(cursor.fetchone()[0]))

            if total_tagihan <= 0:
                raise ValueError("Transaksi belum memiliki tagihan")

            if nominal_bayar < total_tagihan:
                raise ValueError(
                    "Nominal pembayaran kurang dari total tagihan"
                )

            kembalian = nominal_bayar - total_tagihan

            # Menyimpan pembayaran.
            cursor.execute("""
                INSERT INTO pembayaran (
                    id_transaksi,
                    total_tagihan,
                    nominal_bayar,
                    kembalian,
                    status,
                    tanggal_bayar
                )
                VALUES (%s, %s, %s, %s, 'Lunas', CURRENT_TIMESTAMP)
                RETURNING
                    id_pembayaran,
                    tanggal_bayar
            """, (
                id_transaksi,
                total_tagihan,
                nominal_bayar,
                kembalian
            ))

            id_pembayaran, tanggal_bayar = cursor.fetchone()

            # Mengubah status transaksi setelah pembayaran berhasil.
            cursor.execute("""
                UPDATE transaksi_servis
                SET status = 'Lunas'
                WHERE id_transaksi = %s
            """, (id_transaksi,))

            conn.commit()

            return Pembayaran(
                id_pembayaran,
                id_transaksi,
                total_tagihan,
                nominal_bayar,
                kembalian,
                "Lunas",
                tanggal_bayar
            )

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def riwayat_pembayaran():
        conn = get_connection()

        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database")

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    p.id_pembayaran,
                    p.id_transaksi,
                    t.nomor_transaksi,
                    p.total_tagihan,
                    p.nominal_bayar,
                    p.kembalian,
                    p.status,
                    p.tanggal_bayar
                FROM pembayaran p
                JOIN transaksi_servis t
                    ON p.id_transaksi = t.id_transaksi
                ORDER BY p.tanggal_bayar DESC
            """)

            kolom = [desc[0] for desc in cursor.description]

            return [
                dict(zip(kolom, baris))
                for baris in cursor.fetchall()
            ]

        finally:
            conn.close()
