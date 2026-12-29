import tkinter as tk
from tkinter import ttk, messagebox

from services.transaksi_service import TransaksiService


class RiwayatPage:
    def __init__(self, parent):
        self.parent = parent
        self.service = TransaksiService()

        self.frame = ttk.Frame(parent, padding=15)
        self.frame.pack(fill="both", expand=True)

        self.buat_judul()
        self.buat_pencarian()
        self.buat_tabel()
        self.muat_data()

    def buat_judul(self):
        ttk.Label(
            self.frame,
            text="Riwayat Servis",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=(0, 12))

    def buat_pencarian(self):
        area = ttk.Frame(self.frame)
        area.pack(fill="x", pady=(0, 10))

        ttk.Label(
            area,
            text="Cari nomor polisi / pelanggan:",
        ).pack(side="left", padx=(0, 8))

        self.input_cari = ttk.Entry(area, width=30)
        self.input_cari.pack(side="left", padx=5)

        ttk.Button(
            area,
            text="Cari",
            command=self.cari_data,
        ).pack(side="left", padx=3)

        ttk.Button(
            area,
            text="Tampilkan Semua",
            command=self.muat_data,
        ).pack(side="left", padx=3)

    def buat_tabel(self):
        area = ttk.Frame(self.frame)
        area.pack(fill="both", expand=True)

        self.kolom = (
            "nomor",
            "antrean",
            "tanggal",
            "pelanggan",
            "motor",
            "mekanik",
            "keluhan",
            "hasil_pemeriksaan",
            "hasil_pengerjaan",
            "status",
        )

        self.tabel = ttk.Treeview(
            area,
            columns=self.kolom,
            show="headings",
            height=16,
        )

        judul = {
            "nomor": ("Nomor Transaksi", 155),
            "antrean": ("Antrean", 70),
            "tanggal": ("Tanggal", 100),
            "pelanggan": ("Pelanggan", 130),
            "motor": ("Nomor Polisi", 110),
            "mekanik": ("Mekanik", 120),
            "keluhan": ("Keluhan", 160),
            "hasil_pemeriksaan": ("Hasil Pemeriksaan", 180),
            "hasil_pengerjaan": ("Hasil Pengerjaan", 180),
            "status": ("Status", 110),
        }

        for key, (label, lebar) in judul.items():
            self.tabel.heading(key, text=label)
            self.tabel.column(
                key,
                width=lebar,
                minwidth=50,
            )

        scrollbar_y = ttk.Scrollbar(
            area,
            orient="vertical",
            command=self.tabel.yview,
        )
        scrollbar_x = ttk.Scrollbar(
            area,
            orient="horizontal",
            command=self.tabel.xview,
        )

        self.tabel.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set,
        )

        self.tabel.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")

        area.rowconfigure(0, weight=1)
        area.columnconfigure(0, weight=1)

    def tampilkan_data(self, daftar):
        self.tabel.delete(*self.tabel.get_children())

        for data in daftar:
            self.tabel.insert(
                "",
                "end",
                values=(
                    data.get("nomor_transaksi", ""),
                    data.get("nomor_antrean", ""),
                    data.get("tanggal", ""),
                    data.get("nama_pelanggan", ""),
                    data.get("nomor_polisi", ""),
                    data.get("nama_mekanik", ""),
                    data.get("keluhan", ""),
                    data.get("hasil_pemeriksaan", ""),
                    data.get("hasil_pengerjaan", ""),
                    data.get("status", ""),
                ),
            )

    def muat_data(self):
        try:
            daftar = self.service.tampil_semua()
            self.tampilkan_data(daftar)
        except Exception as error:
            messagebox.showerror(
                "Gagal Memuat Riwayat",
                str(error),
            )

    def cari_data(self):
        keyword = self.input_cari.get().strip().lower()

        if not keyword:
            self.muat_data()
            return

        try:
            daftar = self.service.tampil_semua()

            hasil = [
                data for data in daftar
                if keyword in str(
                    data.get("nama_pelanggan", "")
                ).lower()
                or keyword in str(
                    data.get("nomor_polisi", "")
                ).lower()
            ]

            self.tampilkan_data(hasil)

        except Exception as error:
            messagebox.showerror(
                "Pencarian Gagal",
                str(error),
            )
