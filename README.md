# BengkelPro

BengkelPro adalah aplikasi desktop berbasis Python untuk mengelola data bengkel sepeda motor, transaksi servis, pembayaran, riwayat servis, dan laporan.

## Teknologi

- Python
- Tkinter/ttk
- PostgreSQL
- psycopg2

## Persyaratan

- Python 3.10 atau lebih baru
- PostgreSQL
- Git

## Instalasi

1. Clone repository:

```bash
git clone <URL_REPOSITORY>
cd BengkelPro
```

2. Buat dan aktifkan virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Instal dependency:

```bash
pip install -r requirements.txt
```

4. Buat database PostgreSQL bernama `bengkelpro_db`, atau sesuaikan nama melalui variabel lingkungan.

5. Konfigurasikan koneksi database dengan variabel lingkungan PowerShell:

```powershell
$env:BENGKELPRO_DB_HOST = "localhost"
$env:BENGKELPRO_DB_NAME = "bengkelpro_db"
$env:BENGKELPRO_DB_USER = "postgres"
$env:BENGKELPRO_DB_PASSWORD = "PASSWORD_POSTGRES_ANDA"
$env:BENGKELPRO_DB_PORT = "5433"
```

Nilai port dapat disesuaikan dengan konfigurasi PostgreSQL lokal. Jangan menyimpan password ke dalam source code.

6. Jalankan inisialisasi database:

```bash
python -m database.init_db
```

Perintah tersebut membaca `database/schema.sql` dan membuat struktur tabel pada database yang dikonfigurasi.

## Menjalankan Aplikasi

```bash
python main.py
```

## Struktur Utama

- `database/` - koneksi, schema, dan inisialisasi database
- `models/` - model data dan validasi OOP
- `services/` - operasi database dan logika layanan
- `gui/` - tampilan Tkinter/ttk
- `main.py` - entry point aplikasi
- `config.py` - konfigurasi database melalui variabel lingkungan
