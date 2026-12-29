import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation

from services.pembayaran_service import PembayaranService


class PembayaranPage:
    def __init__(self, parent):
        self.parent = parent
        self.service = PembayaranService()
        self.id_transaksi = None
        self.total_tagihan = Decimal("0")

        self.frame = ttk.Frame(parent, padding=15)
        self.frame.pack(fill="both", expand=True)

        self.buat_judul()
        self.buat_form()
        self.buat_tabel()
        self.muat_riwayat()

    def buat_judul(self):
        ttk.Label(
            self.frame,
            text="Pembayaran Servis",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=(0, 12))

    def buat_form(self):
        form = ttk.LabelFrame(
            self.frame,
            text="Form Pembayaran",
            padding=12,
        )
        form.pack(fill="x", pady=(0, 12))

        ttk.Label(form, text="ID Transaksi").grid(
            row=0, column=0, sticky="w", padx=5, pady=6
        )

        self.input_transaksi = ttk.Entry(form, width=25)
        self.input_transaksi.grid(
            row=0, column=1, sticky="w", padx=5, pady=6
        )
        self.input_transaksi.bind(
            "<<FocusOut>>",
            self.input_transaksi_berubah,
        )
        self.input_transaksi.bind(
            "<KeyRelease>",
            self.input_transaksi_berubah,
        )

        ttk.Button(
            form,
            text="Hitung Tagihan",
            command=self.hitung_tagihan,
        ).grid(row=0, column=2, padx=8)

        ttk.Label(form, text="Total Tagihan").grid(
            row=1, column=0, sticky="w", padx=5, pady=6
        )

        self.label_total = ttk.Label(
            form,
            text="Rp 0",
            font=("Segoe UI", 11, "bold"),
        )
        self.label_total.grid(
            row=1, column=1, sticky="w", padx=5, pady=6
        )

        ttk.Label(form, text="Nominal Pembayaran").grid(
            row=2, column=0, sticky="w", padx=5, pady=6
        )

        self.input_bayar = ttk.Entry(form, width=25)
        self.input_bayar.grid(
            row=2, column=1, sticky="w", padx=5, pady=6
        )

        ttk.Button(
            form,
            text="Proses Pembayaran",
            command=self.proses_pembayaran,
        ).grid(row=2, column=2, padx=8)

        form.columnconfigure(1, weight=1)

    def buat_tabel(self):
        area = ttk.LabelFrame(
            self.frame,
            text="Riwayat Pembayaran",
            padding=8,
        )
        area.pack(fill="both", expand=True)

        self.kolom = (
            "id_pembayaran",
            "nomor_transaksi",
            "total_tagihan",
            "nominal_bayar",
            "kembalian",
            "status",
            "tanggal_bayar",
        )

        self.tabel = ttk.Treeview(
            area,
            columns=self.kolom,
            show="headings",
            height=12,
        )

        judul = {
            "id_pembayaran": ("ID", 50),
            "nomor_transaksi": ("Nomor Transaksi", 160),
            "total_tagihan": ("Total Tagihan", 120),
            "nominal_bayar": ("Nominal Bayar", 120),
            "kembalian": ("Kembalian", 120),
            "status": ("Status", 90),
            "tanggal_bayar": ("Tanggal Bayar", 160),
        }

        for key, (label, lebar) in judul.items():
            self.tabel.heading(key, text=label)
            self.tabel.column(key, width=lebar, minwidth=50)

        scrollbar = ttk.Scrollbar(
            area,
            orient="vertical",
            command=self.tabel.yview,
        )
        self.tabel.configure(yscrollcommand=scrollbar.set)

        self.tabel.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        ttk.Button(
            area,
            text="Refresh",
            command=self.muat_riwayat,
        ).pack(anchor="e", pady=(6, 0))

    @staticmethod
    def format_rupiah(nilai):
        nilai = Decimal(str(nilai))
        return "Rp " + f"{nilai:,.0f}".replace(",", ".")

    def hitung_tagihan(self):
        try:
            id_transaksi = int(self.input_transaksi.get().strip())

            hasil = self.service.hitung_tagihan(
                id_transaksi
            )

            self.id_transaksi = id_transaksi
            self.total_tagihan = Decimal(str(hasil["total_tagihan"]))

            self.label_total.config(
                text=self.format_rupiah(self.total_tagihan)
            )

        except (ValueError, InvalidOperation):
            self.reset_hasil_tagihan()
            messagebox.showwarning(
                "Input Tidak Valid",
                "Masukkan ID transaksi berupa angka.",
            )
        except Exception as error:
            self.reset_hasil_tagihan()
            messagebox.showerror(
                "Gagal Menghitung Tagihan",
                str(error),
            )

    def input_transaksi_berubah(self, event=None):
        try:
            id_input = int(self.input_transaksi.get().strip())
        except ValueError:
            self.reset_hasil_tagihan()
            return

        if id_input != self.id_transaksi:
            self.reset_hasil_tagihan()

    def reset_hasil_tagihan(self):
        self.id_transaksi = None
        self.total_tagihan = Decimal("0")
        self.label_total.config(text="Rp 0")

    def proses_pembayaran(self):
        try:
            id_input = int(self.input_transaksi.get().strip())

            if self.id_transaksi is None:
                raise ValueError(
                    "Hitung tagihan terlebih dahulu."
                )

            if id_input != self.id_transaksi:
                self.reset_hasil_tagihan()
                raise ValueError(
                    "ID transaksi berubah. Hitung ulang tagihan."
                )

            nominal = Decimal(
                self.input_bayar.get().strip()
            )

            if nominal <= 0:
                raise ValueError(
                    "Nominal pembayaran harus lebih dari nol."
                )

            if nominal < self.total_tagihan:
                raise ValueError(
                    "Nominal pembayaran belum mencukupi."
                )

            konfirmasi = messagebox.askyesno(
                "Konfirmasi Pembayaran",
                "Proses pembayaran sebesar "
                f"{self.format_rupiah(nominal)}?"
            )

            if not konfirmasi:
                return

            pembayaran = self.service.bayar(
                self.id_transaksi,
                nominal,
            )

            messagebox.showinfo(
                "Pembayaran Berhasil",
                "Pembayaran berhasil disimpan.\n\n"
                f"Total tagihan: {self.format_rupiah(pembayaran.total_tagihan)}\n"
                f"Dibayar: {self.format_rupiah(pembayaran.nominal_bayar)}\n"
                f"Kembalian: {self.format_rupiah(pembayaran.kembalian)}",
            )

            self.bersihkan_form()
            self.muat_riwayat()

        except (InvalidOperation, ValueError) as error:
            messagebox.showwarning(
                "Input Tidak Valid",
                str(error),
            )
        except Exception as error:
            messagebox.showerror(
                "Pembayaran Gagal",
                str(error),
            )

    def muat_riwayat(self):
        try:
            self.tabel.delete(*self.tabel.get_children())

            daftar = self.service.riwayat_pembayaran()

            for data in daftar:
                self.tabel.insert(
                    "",
                    "end",
                    values=(
                        data.get("id_pembayaran", ""),
                        data.get("nomor_transaksi", ""),
                        self.format_rupiah(
                            data.get("total_tagihan", 0)
                        ),
                        self.format_rupiah(
                            data.get("nominal_bayar", 0)
                        ),
                        self.format_rupiah(
                            data.get("kembalian", 0)
                        ),
                        data.get("status", ""),
                        data.get("tanggal_bayar", ""),
                    ),
                )

        except Exception as error:
            messagebox.showerror(
                "Gagal Memuat Riwayat",
                str(error),
            )

    def bersihkan_form(self):
        self.id_transaksi = None
        self.total_tagihan = Decimal("0")

        self.input_transaksi.delete(0, "end")
        self.input_bayar.delete(0, "end")
        self.label_total.config(text="Rp 0")
