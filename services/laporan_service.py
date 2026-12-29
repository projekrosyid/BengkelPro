from database.connection import get_connection


class LaporanService:

    def statistik_dashboard(self):
        conn = get_connection()

        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database.")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT COUNT(*) FROM pelanggan
                """)
                jumlah_pelanggan = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(*) FROM motor
                """)
                jumlah_motor = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM mekanik
                    WHERE status = 'Aktif'
                """)
                jumlah_mekanik = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM transaksi_servis
                    WHERE status NOT IN ('Lunas', 'Dibatalkan')
                """)
                transaksi_aktif = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COALESCE(SUM(total_tagihan), 0)
                    FROM pembayaran
                    WHERE status = 'Lunas'
                """)
                total_pendapatan = cursor.fetchone()[0]

                cursor.execute("""
                    SELECT COUNT(*)
                    FROM transaksi_servis
                    WHERE tanggal >= CURRENT_DATE
                      AND tanggal < CURRENT_DATE + INTERVAL '1 day'
                """)
                servis_hari_ini = cursor.fetchone()[0]

            return {
                "pelanggan": jumlah_pelanggan,
                "motor": jumlah_motor,
                "mekanik": jumlah_mekanik,
                "transaksi_aktif": transaksi_aktif,
                "pendapatan": total_pendapatan,
                "servis_hari_ini": servis_hari_ini,
            }

        finally:
            conn.close()

    def laporan_servis(self):
        conn = get_connection()

        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database.")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        ts.id_transaksi,
                        ts.nomor_transaksi,
                        ts.nomor_antrean,
                        ts.tanggal,
                        p.nama AS nama_pelanggan,
                        m.nomor_polisi,
                        mk.nama AS nama_mekanik,
                        ts.keluhan,
                        ts.hasil_pengerjaan,
                        ts.status,
                        COALESCE(pb.total_tagihan, 0) AS total_tagihan
                    FROM transaksi_servis ts
                    JOIN pelanggan p
                        ON ts.id_pelanggan = p.id_pelanggan
                    JOIN motor m
                        ON ts.id_motor = m.id_motor
                    LEFT JOIN mekanik mk
                        ON ts.id_mekanik = mk.id_mekanik
                    LEFT JOIN pembayaran pb
                        ON ts.id_transaksi = pb.id_transaksi
                    ORDER BY ts.id_transaksi DESC
                """)

                kolom = [
                    "id_transaksi",
                    "nomor_transaksi",
                    "nomor_antrean",
                    "tanggal",
                    "nama_pelanggan",
                    "nomor_polisi",
                    "nama_mekanik",
                    "keluhan",
                    "hasil_pengerjaan",
                    "status",
                    "total_tagihan",
                ]

                return [
                    dict(zip(kolom, baris))
                    for baris in cursor.fetchall()
                ]

        finally:
            conn.close()

    def laporan_pendapatan(self):
        conn = get_connection()

        if conn is None:
            raise ConnectionError("Tidak dapat terhubung ke database.")

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        pb.id_pembayaran,
                        ts.nomor_transaksi,
                        p.nama AS nama_pelanggan,
                        pb.total_tagihan,
                        pb.nominal_bayar,
                        pb.kembalian,
                        pb.status,
                        pb.tanggal_bayar
                    FROM pembayaran pb
                    JOIN transaksi_servis ts
                        ON pb.id_transaksi = ts.id_transaksi
                    JOIN pelanggan p
                        ON ts.id_pelanggan = p.id_pelanggan
                    ORDER BY pb.tanggal_bayar DESC
                """)

                kolom = [
                    "id_pembayaran",
                    "nomor_transaksi",
                    "nama_pelanggan",
                    "total_tagihan",
                    "nominal_bayar",
                    "kembalian",
                    "status",
                    "tanggal_bayar",
                ]

                data = [
                    dict(zip(kolom, baris))
                    for baris in cursor.fetchall()
                ]

                cursor.execute("""
                    SELECT COALESCE(SUM(total_tagihan), 0)
                    FROM pembayaran
                    WHERE status = 'Lunas'
                """)

                total_pendapatan = cursor.fetchone()[0]

                return {
                    "data": data,
                    "total_pendapatan": total_pendapatan,
                }

        finally:
            conn.close()
