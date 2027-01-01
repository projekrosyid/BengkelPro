# gui/master_data.py

import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation

from services.pelanggan_service import PelangganService
from services.motor_service import MotorService
from services.mekanik_service import MekanikService
from services.supplier_service import SupplierService
from services.sparepart_service import SparepartService
from services.layanan_service import LayananService


# Konfigurasi seluruh halaman master data.
# Format field: (nama_kolom, label, tipe_data, pilihan)
KONFIGURASI = {
    "Pelanggan": {
        "service": PelangganService,
        "id_key": "id_pelanggan",
        "fields": [
            ("nama", "Nama Pelanggan", "text", None),
            ("alamat", "Alamat", "text", None),
            ("telepon", "Nomor Telepon", "text", None),
        ],
        "columns": [
            ("id_pelanggan", "ID", 55),
            ("nama", "Nama Pelanggan", 180),
            ("alamat", "Alamat", 230),
            ("telepon", "Telepon", 130),
        ],
    },
    "Motor": {
        "service": MotorService,
        "id_key": "id_motor",
        "fields": [
            ("id_pelanggan", "ID Pelanggan", "int", None),
            ("nomor_polisi", "Nomor Polisi", "text", None),
            ("merek", "Merek", "text", None),
            ("tipe", "Tipe Motor", "text", None),
            ("tahun", "Tahun", "int", None),
            ("kapasitas_cc", "Kapasitas CC", "int", None),
            ("transmisi", "Transmisi", "text", None),
        ],
        "columns": [
            ("id_motor", "ID", 45),
            ("id_pelanggan", "ID Pelanggan", 85),
            ("nomor_polisi", "Nomor Polisi", 110),
            ("merek", "Merek", 100),
            ("tipe", "Tipe Motor", 120),
            ("tahun", "Tahun", 65),
            ("kapasitas_cc", "CC", 55),
            ("transmisi", "Transmisi", 85),
        ],
    },
    "Mekanik": {
        "service": MekanikService,
        "id_key": "id_mekanik",
        "fields": [
            ("nama", "Nama Mekanik", "text", None),
            ("keahlian", "Keahlian", "text", None),
            ("status", "Status", "choice", ["Aktif", "Nonaktif"]),
        ],
        "columns": [
            ("id_mekanik", "ID", 55),
            ("nama", "Nama Mekanik", 180),
            ("keahlian", "Keahlian", 180),
            ("status", "Status", 100),
        ],
    },
    "Supplier": {
        "service": SupplierService,
        "id_key": "id_supplier",
        "fields": [
            ("nama", "Nama Supplier", "text", None),
            ("alamat", "Alamat", "text", None),
            ("telepon", "Nomor Telepon", "text", None),
        ],
        "columns": [
            ("id_supplier", "ID", 55),
            ("nama", "Nama Supplier", 180),
            ("alamat", "Alamat", 230),
            ("telepon", "Telepon", 130),
        ],
    },
    "Sparepart": {
        "service": SparepartService,
        "id_key": "id_sparepart",
        "fields": [
            ("id_supplier", "ID Supplier", "int", None),
            ("nama", "Nama Sparepart", "text", None),
            ("harga", "Harga", "decimal", None),
            ("stok", "Stok", "int", None),
        ],
        "columns": [
            ("id_sparepart", "ID", 55),
            ("id_supplier", "ID Supplier", 85),
            ("nama", "Nama Sparepart", 190),
            ("harga", "Harga", 120),
            ("stok", "Stok", 70),
        ],
    },
    "Layanan Servis": {
        "service": LayananService,
        "id_key": "id_layanan",
        "fields": [
            ("nama", "Nama Layanan", "text", None),
            (
                "jenis",
                "Jenis Layanan",
                "choice",
                [
                    "ServisRingan",
                    "TuneUp",
                    "ServisBesar",
                    "PemeriksaanSaja",
                ],
            ),
            ("biaya_dasar", "Biaya Dasar", "decimal", None),
            ("deskripsi", "Deskripsi", "text", None),
        ],
        "columns": [
            ("id_layanan", "ID", 55),
            ("nama", "Nama Layanan", 160),
            ("jenis", "Jenis", 120),
            ("biaya_dasar", "Biaya Dasar", 120),
            ("deskripsi", "Deskripsi", 220),
        ],
    },
}


class MasterDataPage:
    def __init__(self, parent, nama_halaman):
        self.parent = parent
        self.nama_halaman = nama_halaman
        self.konfig = KONFIGURASI[nama_halaman]
        self.service = self.konfig["service"]()
        self.id_terpilih = None
        self.input_fields = {}

        self.frame = ttk.Frame(parent, padding=15)
        self.frame.pack(fill="both", expand=True)

        self.buat_judul()
        self.buat_form()
        self.buat_tombol()
        self.buat_tabel()
        self.muat_data()

    def buat_judul(self):
        ttk.Label(
            self.frame,
            text=f"Data {self.nama_halaman}",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=(0, 12))

    def buat_form(self):
        form = ttk.LabelFrame(
            self.frame,
            text="Form Data",
            padding=10,
        )
        form.pack(fill="x", pady=(0, 10))

        for index, (key, label, tipe, pilihan) in enumerate(
            self.konfig["fields"]
        ):
            baris = index // 2
            kolom = (index % 2) * 2

            ttk.Label(form, text=label).grid(
                row=baris,
                column=kolom,
                sticky="w",
                padx=(5, 8),
                pady=6,
            )

            if tipe == "choice":
                widget = ttk.Combobox(
                    form,
                    values=pilihan,
                    state="readonly",
                    width=25,
                )
                if pilihan:
                    widget.set(pilihan[0])
            else:
                widget = ttk.Entry(form, width=28)

            widget.grid(
                row=baris,
                column=kolom + 1,
                sticky="ew",
                padx=(0, 15),
                pady=6,
            )

            self.input_fields[key] = widget

        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

    def buat_tombol(self):
        area = ttk.Frame(self.frame)
        area.pack(fill="x", pady=(0, 10))

        ttk.Button(
            area, text="Tambah", command=self.tambah_data
        ).pack(side="left", padx=3)

        ttk.Button(
            area, text="Ubah", command=self.ubah_data
        ).pack(side="left", padx=3)

        ttk.Button(
            area, text="Hapus", command=self.hapus_data
        ).pack(side="left", padx=3)

        ttk.Button(
            area, text="Bersihkan", command=self.bersihkan_form
        ).pack(side="left", padx=3)

        ttk.Button(
            area, text="Refresh", command=self.muat_data
        ).pack(side="left", padx=3)

        self.input_cari = ttk.Entry(area, width=25)
        self.input_cari.pack(side="right", padx=3)

        ttk.Button(
            area, text="Cari", command=self.cari_data
        ).pack(side="right", padx=3)

    def buat_tabel(self):
        area_tabel = ttk.Frame(self.frame)
        area_tabel.pack(fill="both", expand=True)

        nama_kolom = [
            kolom[0] for kolom in self.konfig["columns"]
        ]

        self.tabel = ttk.Treeview(
            area_tabel,
            columns=nama_kolom,
            show="headings",
            height=14,
        )

        for key, judul, lebar in self.konfig["columns"]:
            self.tabel.heading(key, text=judul)
            self.tabel.column(
                key,
                width=lebar,
                minwidth=45,
                anchor="w",
            )

        scrollbar = ttk.Scrollbar(
            area_tabel,
            orient="vertical",
            command=self.tabel.yview,
        )
        self.tabel.configure(yscrollcommand=scrollbar.set)

        self.tabel.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tabel.bind(
            "<<TreeviewSelect>>",
            self.pilih_data,
        )

    def ambil_nilai_form(self):
        hasil = []

        for key, label, tipe, pilihan in self.konfig["fields"]:
            nilai = self.input_fields[key].get().strip()

            if not nilai and key == "id_supplier":
                hasil.append(None)
                continue

            if not nilai:
                raise ValueError(f"{label} belum diisi.")

            try:
                if tipe == "int":
                    nilai = int(nilai)
                elif tipe == "decimal":
                    nilai = Decimal(nilai)
            except (ValueError, InvalidOperation):
                raise ValueError(f"{label} harus berupa angka.")

            hasil.append(nilai)

        return hasil

    def normalisasi_data(self, objek):
        if isinstance(objek, dict):
            data = objek
        else:
            data = objek.get_info()

        return data

    def tampilkan_data(self, daftar):
        self.tabel.delete(*self.tabel.get_children())

        for objek in daftar:
            data = self.normalisasi_data(objek)

            nilai_baris = []
            for key, judul, lebar in self.konfig["columns"]:
                nilai_baris.append(data.get(key, ""))

            self.tabel.insert("", "end", values=nilai_baris)

    def muat_data(self):
        try:
            daftar = self.service.tampil_semua()
            self.tampilkan_data(daftar)
        except Exception as error:
            messagebox.showerror(
                "Gagal Memuat Data",
                str(error),
            )

    def tambah_data(self):
        try:
            nilai = self.ambil_nilai_form()
            self.service.tambah(*nilai)

            messagebox.showinfo(
                "Berhasil",
                f"Data {self.nama_halaman} berhasil ditambahkan.",
            )

            self.bersihkan_form()
            self.muat_data()

        except Exception as error:
            messagebox.showerror("Gagal Menambah Data", str(error))

    def ubah_data(self):
        if self.id_terpilih is None:
            messagebox.showwarning(
                "Peringatan",
                "Pilih data yang ingin diubah dari tabel.",
            )
            return

        try:
            nilai = self.ambil_nilai_form()
            self.service.ubah(self.id_terpilih, *nilai)

            messagebox.showinfo(
                "Berhasil",
                f"Data {self.nama_halaman} berhasil diubah.",
            )

            self.bersihkan_form()
            self.muat_data()

        except Exception as error:
            messagebox.showerror("Gagal Mengubah Data", str(error))

    def hapus_data(self):
        if self.id_terpilih is None:
            messagebox.showwarning(
                "Peringatan",
                "Pilih data yang ingin dihapus dari tabel.",
            )
            return

        konfirmasi = messagebox.askyesno(
            "Konfirmasi",
            "Yakin ingin menghapus data yang dipilih?",
        )

        if not konfirmasi:
            return

        try:
            self.service.hapus(self.id_terpilih)

            messagebox.showinfo(
                "Berhasil",
                "Data berhasil dihapus.",
            )

            self.bersihkan_form()
            self.muat_data()

        except Exception as error:
            messagebox.showerror("Gagal Menghapus Data", str(error))

    def cari_data(self):
        keyword = self.input_cari.get().strip()

        if not keyword:
            self.muat_data()
            return

        try:
            daftar = self.service.cari(keyword)
            self.tampilkan_data(daftar)
        except Exception as error:
            messagebox.showerror("Pencarian Gagal", str(error))

    def pilih_data(self, event=None):
        pilihan = self.tabel.selection()

        if not pilihan:
            return

        nilai_baris = self.tabel.item(pilihan[0], "values")
        if not nilai_baris:
            return

        self.id_terpilih = int(nilai_baris[0])

        for index, (key, label, tipe, pilihan_opsi) in enumerate(
            self.konfig["fields"]
        ):
            widget = self.input_fields[key]
            nilai = str(nilai_baris[index + 1])

            if key == "id_supplier" and nilai in ("", "None"):
                widget.delete(0, "end")
                continue

            widget.delete(0, "end") if isinstance(widget, ttk.Entry) else None

            if isinstance(widget, ttk.Combobox):
                widget.set(nilai)
            else:
                widget.insert(0, nilai)

    def bersihkan_form(self):
        self.id_terpilih = None

        for key, widget in self.input_fields.items():
            if isinstance(widget, ttk.Combobox):
                pilihan = widget["values"]
                widget.set(pilihan[0] if pilihan else "")
            else:
                widget.delete(0, "end")

        for item in self.tabel.selection():
            self.tabel.selection_remove(item)