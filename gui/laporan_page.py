import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal

from services.laporan_service import LaporanService


class LaporanPage:
    def __init__(self, parent):
        self.parent = parent
        self.service = LaporanService()

        self.frame = ttk.Frame(parent, padding=15)
        self.frame.pack(fill="both", expand=True)

        self.buat_judul()
        self.buat_menu_laporan()
        self.buat_tabel()

        self.tampilkan_laporan_servis()

    def buat_judul(self):
        ttk.Label(
            self.frame,
            text="Laporan BengkelPro",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=(0, 12))

    def buat_menu_laporan(self):
        area = ttk.Frame(self.frame)
        area.pack(fill="x", pady=(0, 10))

        ttk.Button(
            area,
            text="Laporan Servis",
            command=self.tampilkan_laporan_servis,
        ).pack(side="left", padx=3)

        ttk.Button(
            area,
            text="Laporan Pendapatan",
            command=self.tampilkan_laporan_pendapatan,
        ).pack(side="left", padx=3)

        self.label_ringkasan = ttk.Label(
            area,
            text="",
            font=("Segoe UI", 10, "bold"),
        )
        self.label_ringkasan.pack(side="right", padx=5)

    def buat_tabel(self):
        area = ttk.Frame(self.frame)
        area.pack(fill="both", expand=True)

        self.tabel = ttk.Treeview(
            area,
            show="headings",
            height=17,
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

    @staticmethod
    def format_rupiah(nilai):
        nilai = Decimal(str(nilai or 0))
        return "Rp " + f"{nilai:,.0f}".replace(",", ".")

    def atur_kolom(self, kolom):
        self.tabel.delete(*self.tabel.get_children())

        self.tabel["columns"] = kolom

        for nama in kolom:
            self.tabel.heading(
                nama,
                text=nama.replace("_", " ").title(),
            )
            self.tabel.column(
                nama,
                width=145,
                minwidth=70,
                anchor="w",
            )

    def tampilkan_laporan_servis(self):
        try:
            data = self.service.laporan_servis()

            kolom = [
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

            self.atur_kolom(kolom)

            for baris in data:
                nilai = [
                    baris.get(k, "")
                    for k in kolom
                ]

                nilai[-1] = self.format_rupiah(nilai[-1])

                self.tabel.insert(
                    "",
                    "end",
                    values=nilai,
                )

            self.label_ringkasan.config(
                text=f"Jumlah transaksi: {len(data)}"
            )

        except Exception as error:
            messagebox.showerror(
                "Gagal Memuat Laporan",
                str(error),
            )

    def tampilkan_laporan_pendapatan(self):
        try:
            hasil = self.service.laporan_pendapatan()
            data = hasil["data"]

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

            self.atur_kolom(kolom)

            for baris in data:
                nilai = [
                    baris.get(k, "")
                    for k in kolom
                ]

                for indeks in (3, 4, 5):
                    nilai[indeks] = self.format_rupiah(
                        nilai[indeks]
                    )

                self.tabel.insert(
                    "",
                    "end",
                    values=nilai,
                )

            self.label_ringkasan.config(
                text=(
                    "Total pendapatan: "
                    f"{self.format_rupiah(hasil['total_pendapatan'])}"
                )
            )

        except Exception as error:
            messagebox.showerror(
                "Gagal Memuat Laporan",
                str(error),
            )
