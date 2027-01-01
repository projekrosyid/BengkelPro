from database.connection import get_connection
from decimal import Decimal
from models.pembayaran import Pembayaran


class PembayaranService:

    @staticmethod
    def hitung_tagihan(id_transaksi):
        conn = get_connection()

        if conn is None:
            raise ConnectionError(
                "Tidak dapat terhubung ke database."
            )

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT status
                FROM transaksi_servis
                WHERE id_transaksi = %s
            """, (id_transaksi,))

            transaksi = cursor.fetchone()

            if transaksi is None:
                raise ValueError("Transaksi tidak ditemukan.")

            status = transaksi[0]

            if status == "Lunas":
                raise ValueError(
                    "Transaksi ini sudah lunas."
                )

            if status != "Selesai":
                raise ValueError(
                    "Tagihan hanya dapat dihitung "
                    "setelah servis selesai."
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
                    "Layanan Pemeriksaan Saja tidak memerlukan pembayaran."
                )

            cursor.execute("""
                SELECT
                    COALESCE(
                        (
                            SELECT SUM(subtotal)
                            FROM detail_layanan
                            WHERE id_transaksi = %s
                        ), 0
                    ),
                    COALESCE(
                        (
                            SELECT SUM(subtotal)
                            FROM detail_sparepart
                            WHERE id_transaksi = %s
                        ), 0
                    )
            """, (id_transaksi, id_transaksi))

            hasil = cursor.fetchone()

            biaya_layanan = Decimal(str(hasil[0]))
            biaya_sparepart = Decimal(str(hasil[1]))
            total_tagihan = biaya_layanan + biaya_sparepart

            if total_tagihan <= 0:
                raise ValueError(
                    "Transaksi belum memiliki detail tagihan."
                )

            return {
                "biaya_layanan": biaya_layanan,
                "biaya_sparepart": biaya_sparepart,
                "total_tagihan": total_tagihan
            }

        finally:
            conn.close()

    @staticmethod
    def bayar(id_transaksi, nominal_bayar):
        nominal_bayar = Decimal(str(nominal_bayar))

        if nominal_bayar <= 0:
            raise ValueError(
                "Nominal pembayaran harus lebih dari nol."
            )

        conn = get_connection()

        if conn is None:
            raise ConnectionError(
                "Tidak dapat terhubung ke database."
            )

        try:
            cursor = conn.cursor()

            # Mengunci transaksi selama proses pembayaran.
            cursor.execute("""
                SELECT status
                FROM transaksi_servis
                WHERE id_transaksi = %s
                FOR UPDATE
            """, (id_transaksi,))

            transaksi = cursor.fetchone()

            if transaksi is None:
                raise ValueError("Transaksi tidak ditemukan.")

            if transaksi[0] != "Selesai":
                raise ValueError(
                    "Transaksi harus berstatus Selesai "
                    "dan belum Lunas."
                )

            # Periksa pembayaran sebelumnya.
            cursor.execute("""
                SELECT id_pembayaran
                FROM pembayaran
                WHERE id_transaksi = %s
            """, (id_transaksi,))

            if cursor.fetchone() is not None:
                raise ValueError(
                    "Transaksi ini sudah memiliki pembayaran."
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
                    "Layanan Pemeriksaan Saja tidak memerlukan pembayaran."
                )

            # Hitung ulang tagihan langsung dari database.
            cursor.execute("""
                SELECT
                    COALESCE(
                        (
                            SELECT SUM(subtotal)
                            FROM detail_layanan
                            WHERE id_transaksi = %s
                        ), 0
                    )
                    +
                    COALESCE(
                        (
                            SELECT SUM(subtotal)
                            FROM detail_sparepart
                            WHERE id_transaksi = %s
                        ), 0
                    )
            """, (id_transaksi, id_transaksi))

            total_tagihan = Decimal(
                str(cursor.fetchone()[0])
            )

            if total_tagihan <= 0:
                raise ValueError(
                    "Transaksi belum memiliki tagihan."
                )

            if nominal_bayar < total_tagihan:
                raise ValueError(
                    "Nominal pembayaran kurang dari "
                    "total tagihan."
                )

            kembalian = nominal_bayar - total_tagihan

            # Simpan pembayaran.
            cursor.execute("""
                INSERT INTO pembayaran (
                    id_transaksi,
                    total_tagihan,
                    nominal_bayar,
                    kembalian,
                    status,
                    tanggal_bayar
                )
                VALUES (
                    %s, %s, %s, %s,
                    'Lunas', CURRENT_TIMESTAMP
                )
                RETURNING id_pembayaran, tanggal_bayar
            """, (
                id_transaksi,
                total_tagihan,
                nominal_bayar,
                kembalian
            ))

            hasil = cursor.fetchone()

            id_pembayaran = hasil[0]
            tanggal_bayar = hasil[1]

            # Ubah status transaksi.
            cursor.execute("""
                UPDATE transaksi_servis
                SET status = 'Lunas'
                WHERE id_transaksi = %s
                  AND status = 'Selesai'
            """, (id_transaksi,))

            if cursor.rowcount != 1:
                raise ValueError(
                    "Status transaksi gagal diperbarui."
                )

            conn.commit()

            return Pembayaran(
                id_pembayaran=id_pembayaran,
                id_transaksi=id_transaksi,
                total_tagihan=total_tagihan,
                nominal_bayar=nominal_bayar,
                kembalian=kembalian,
                status="Lunas",
                tanggal_bayar=tanggal_bayar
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
            raise ConnectionError(
                "Tidak dapat terhubung ke database."
            )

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
                INNER JOIN transaksi_servis t
                    ON p.id_transaksi = t.id_transaksi
                ORDER BY p.tanggal_bayar DESC
            """)

            kolom = [
                deskripsi[0]
                for deskripsi in cursor.description
            ]

            hasil = [
                dict(zip(kolom, baris))
                for baris in cursor.fetchall()
            ]

            return hasil

        finally:
            conn.close()
