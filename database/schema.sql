
-- =========================================
-- DATABASE BENGKELPRO
-- =========================================

-- 1. Pelanggan
CREATE TABLE IF NOT EXISTS pelanggan (
    id_pelanggan SERIAL PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    alamat TEXT,
    telepon VARCHAR(20) NOT NULL
);

-- 2. Motor
CREATE TABLE IF NOT EXISTS motor (
    id_motor SERIAL PRIMARY KEY,
    id_pelanggan INT NOT NULL,
    nomor_polisi VARCHAR(15) UNIQUE NOT NULL,
    merek VARCHAR(50) NOT NULL,
    tipe VARCHAR(50),
    tahun INT CHECK (tahun IS NULL OR tahun >= 1900),
    kapasitas_cc INT CHECK (kapasitas_cc IS NULL OR kapasitas_cc > 0),
    transmisi VARCHAR(20),

    FOREIGN KEY (id_pelanggan)
        REFERENCES pelanggan(id_pelanggan),

    UNIQUE (id_motor, id_pelanggan)
);

-- 3. Mekanik
CREATE TABLE IF NOT EXISTS mekanik (
    id_mekanik SERIAL PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    keahlian VARCHAR(100),
    status VARCHAR(20) DEFAULT 'Aktif'
        CHECK (status IN ('Aktif', 'Nonaktif'))
);

-- 4. Supplier
CREATE TABLE IF NOT EXISTS supplier (
    id_supplier SERIAL PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    alamat TEXT,
    telepon VARCHAR(20)
);

-- 5. Sparepart
CREATE TABLE IF NOT EXISTS sparepart (
    id_sparepart SERIAL PRIMARY KEY,
    id_supplier INT,
    nama VARCHAR(100) NOT NULL,
    harga NUMERIC(12,2) NOT NULL CHECK (harga >= 0),
    stok INT NOT NULL DEFAULT 0 CHECK (stok >= 0),

    FOREIGN KEY (id_supplier)
        REFERENCES supplier(id_supplier)
);

-- 6. Layanan servis
CREATE TABLE IF NOT EXISTS layanan_servis (
    id_layanan SERIAL PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    jenis VARCHAR(30) NOT NULL
        CHECK (jenis IN (
            'ServisRingan',
            'TuneUp',
            'ServisBesar',
            'PemeriksaanSaja'
        )),
    biaya_dasar NUMERIC(12,2) NOT NULL CHECK (biaya_dasar >= 0),
    deskripsi TEXT
);

-- 7. Transaksi servis
CREATE TABLE IF NOT EXISTS transaksi_servis (
    id_transaksi SERIAL PRIMARY KEY,
    nomor_transaksi VARCHAR(30) UNIQUE NOT NULL,
    nomor_antrean VARCHAR(10) NOT NULL,
    tanggal TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    id_pelanggan INT NOT NULL,
    id_motor INT NOT NULL,
    id_mekanik INT,

    keluhan TEXT,
    hasil_pemeriksaan TEXT,
    hasil_pengerjaan TEXT,

    status VARCHAR(30) NOT NULL DEFAULT 'Menunggu'
        CHECK (status IN (
            'Menunggu',
            'Diperiksa',
            'Menunggu Persetujuan',
            'Dalam Pengerjaan',
            'Selesai',
            'Lunas',
            'Dibatalkan'
        )),

    FOREIGN KEY (id_pelanggan)
        REFERENCES pelanggan(id_pelanggan),

    FOREIGN KEY (id_motor, id_pelanggan)
        REFERENCES motor(id_motor, id_pelanggan),

    FOREIGN KEY (id_mekanik)
        REFERENCES mekanik(id_mekanik),

    UNIQUE (tanggal, nomor_antrean)
);

-- 8. Detail layanan
CREATE TABLE IF NOT EXISTS detail_layanan (
    id_detail SERIAL PRIMARY KEY,
    id_transaksi INT NOT NULL,
    id_layanan INT NOT NULL,
    jumlah INT NOT NULL CHECK (jumlah > 0),
    harga_saat_transaksi NUMERIC(12,2) NOT NULL
        CHECK (harga_saat_transaksi >= 0),
    subtotal NUMERIC(12,2) NOT NULL
        CHECK (subtotal >= 0),

    FOREIGN KEY (id_transaksi)
        REFERENCES transaksi_servis(id_transaksi),

    FOREIGN KEY (id_layanan)
        REFERENCES layanan_servis(id_layanan)
);

-- 9. Detail sparepart
CREATE TABLE IF NOT EXISTS detail_sparepart (
    id_detail SERIAL PRIMARY KEY,
    id_transaksi INT NOT NULL,
    id_sparepart INT NOT NULL,
    jumlah INT NOT NULL CHECK (jumlah > 0),
    harga_saat_transaksi NUMERIC(12,2) NOT NULL
        CHECK (harga_saat_transaksi >= 0),
    subtotal NUMERIC(12,2) NOT NULL
        CHECK (subtotal >= 0),

    FOREIGN KEY (id_transaksi)
        REFERENCES transaksi_servis(id_transaksi),

    FOREIGN KEY (id_sparepart)
        REFERENCES sparepart(id_sparepart)
);

-- 10. Pembayaran
CREATE TABLE IF NOT EXISTS pembayaran (
    id_pembayaran SERIAL PRIMARY KEY,
    id_transaksi INT UNIQUE NOT NULL,
    total_tagihan NUMERIC(12,2) NOT NULL
        CHECK (total_tagihan >= 0),
    nominal_bayar NUMERIC(12,2) NOT NULL
        CHECK (nominal_bayar >= 0),
    kembalian NUMERIC(12,2) NOT NULL DEFAULT 0
        CHECK (kembalian >= 0),
    status VARCHAR(20) NOT NULL DEFAULT 'Belum Lunas'
        CHECK (status IN ('Belum Lunas', 'Lunas')),
    tanggal_bayar TIMESTAMP,

    FOREIGN KEY (id_transaksi)
        REFERENCES transaksi_servis(id_transaksi)
);

-- =========================================
-- DATA AWAL LAYANAN SERVIS
-- =========================================

INSERT INTO layanan_servis (nama, jenis, biaya_dasar, deskripsi)
SELECT 'Servis Ringan', 'ServisRingan', 50000,
       'Pemeriksaan dan perawatan ringan motor'
WHERE NOT EXISTS (
    SELECT 1 FROM layanan_servis
    WHERE nama = 'Servis Ringan'
);

INSERT INTO layanan_servis (nama, jenis, biaya_dasar, deskripsi)
SELECT 'Tune Up', 'TuneUp', 100000,
       'Penyetelan dan pemeriksaan performa motor'
WHERE NOT EXISTS (
    SELECT 1 FROM layanan_servis
    WHERE nama = 'Tune Up'
);

INSERT INTO layanan_servis (nama, jenis, biaya_dasar, deskripsi)
SELECT 'Servis Besar', 'ServisBesar', 250000,
       'Pemeriksaan dan perawatan menyeluruh motor'
WHERE NOT EXISTS (
    SELECT 1 FROM layanan_servis
    WHERE nama = 'Servis Besar'
);

-- =========================================
-- INDEX UNTUK PENCARIAN
-- =========================================

CREATE INDEX IF NOT EXISTS idx_motor_pelanggan
ON motor(id_pelanggan);

CREATE INDEX IF NOT EXISTS idx_transaksi_tanggal
ON transaksi_servis(tanggal);

CREATE INDEX IF NOT EXISTS idx_transaksi_status
ON transaksi_servis(status);

CREATE INDEX IF NOT EXISTS idx_transaksi_motor
ON transaksi_servis(id_motor);
