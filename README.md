# BengkelPro

BengkelPro adalah aplikasi desktop berbasis Python untuk sistem informasi manajemen pelayanan dan administrasi bengkel sepeda motor.

Proyek ini menggunakan konsep Object-Oriented Programming (OOP) untuk mengelola data pelanggan, motor, mekanik, supplier, sparepart, layanan, transaksi servis, pembayaran, riwayat, dan laporan.

## Teknologi

- Python
- Tkinter/ttk
- PostgreSQL
- psycopg2-binary

## Persyaratan

- Python sesuai versi yang digunakan untuk pengembangan proyek
- PostgreSQL
- Git
- VS Code (opsional)

## Clone Repository

1. Buka terminal atau PowerShell.
2. Clone repository:

```powershell
git clone https://github.com/projekrosyid/BengkelPro.git
```

3. Masuk ke folder proyek:

```powershell
cd BengkelPro
```

## Membuat Virtual Environment

Buat virtual environment:

```powershell
python -m venv .venv
```

Aktifkan virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

Jika PowerShell memblokir aktivasi script:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

Pastikan prompt terminal menampilkan `(.venv)` sebelum melanjutkan.

## Instalasi Dependency

```powershell
pip install -r requirements.txt
```

Dependency utama yang digunakan adalah `psycopg2-binary`.

## Konfigurasi Database

### Membuat Database

1. Jalankan PostgreSQL.
2. Buka `psql` atau pgAdmin.
3. Buat database lokal:

```sql
CREATE DATABASE bengkelpro_db;
```

Database `bengkelpro_db` adalah nama default yang digunakan [config.py](config.py). Setiap anggota kelompok perlu membuat database lokal masing-masing.

### Environment Variable

[config.py](config.py) membaca environment variable berikut:

- `BENGKELPRO_DB_HOST`
- `BENGKELPRO_DB_NAME`
- `BENGKELPRO_DB_USER`
- `BENGKELPRO_DB_PASSWORD`
- `BENGKELPRO_DB_PORT`

Contoh konfigurasi untuk PostgreSQL lokal dengan host `localhost` dan port `5433`:

```powershell
$env:BENGKELPRO_DB_HOST = "localhost"
$env:BENGKELPRO_DB_NAME = "bengkelpro_db"
$env:BENGKELPRO_DB_USER = "postgres"
$env:BENGKELPRO_DB_PASSWORD = "PASSWORD_POSTGRES_ANDA"
$env:BENGKELPRO_DB_PORT = "5433"
```

Ganti `PASSWORD_POSTGRES_ANDA` dengan password PostgreSQL milik Anda. Jangan menulis password asli ke source code atau mengunggahnya ke GitHub.

Setiap anggota harus menyesuaikan username, password, dan port PostgreSQL dengan instalasi lokal masing-masing. Jika PostgreSQL menggunakan port `5432`, ubah `BENGKELPRO_DB_PORT` menjadi `5432`.

## Inisialisasi Database

Setelah database `bengkelpro_db` dibuat dan environment variable sudah dikonfigurasi, jalankan:

```powershell
python -m database.init_db
```

Perintah tersebut membaca [database/schema.sql](database/schema.sql) dan membuat struktur tabel yang dibutuhkan aplikasi pada database lokal.

Pastikan inisialisasi dijalankan setelah database dibuat dan konfigurasi koneksi sudah benar.

## Menjalankan Aplikasi

Dengan virtual environment tetap aktif dan database sudah dikonfigurasi, jalankan:

```powershell
python main.py
```

## Troubleshooting

### Error koneksi PostgreSQL

- Pastikan PostgreSQL berjalan.
- Pastikan host, username, password, dan port sudah sesuai.
- Periksa kembali environment variable yang telah diset.
- Pastikan database `bengkelpro_db` sudah dibuat.

### Database belum dibuat

Pastikan database sudah dibuat terlebih dahulu melalui pgAdmin atau `psql`, kemudian jalankan:

```powershell
python -m database.init_db
```

### Password atau port salah

Periksa `BENGKELPRO_DB_PASSWORD` dan `BENGKELPRO_DB_PORT` pada terminal yang digunakan. Port PostgreSQL umum adalah `5432`, tetapi proyek ini memiliki contoh konfigurasi port `5433`.

### Dependency belum terpasang

Aktifkan virtual environment, lalu jalankan:

```powershell
pip install -r requirements.txt
```

### Virtual environment belum aktif

Aktifkan kembali virtual environment:

```powershell
.venv\Scripts\Activate.ps1
```

Jika activation diblokir, gunakan:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Catatan Penting

- Jangan mengunggah `.env`, password, token, credential, atau private key ke GitHub.
- Setiap anggota membuat dan mengelola database lokal masing-masing.
- Struktur database tidak otomatis tersinkronisasi melalui GitHub.
- Jika ada pembaruan kode, jalankan:

```powershell
git pull
```
