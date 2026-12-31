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

        # Container utama
        container = ttk.Frame(parent)
        container.pack(fill="both", expand=True)

        # Canvas untuk scroll halaman
        self.canvas = tk.Canvas(
            container,
            highlightthickness=0
        )
        self.canvas.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )

        self.frame = ttk.Frame(
            self.canvas,
            padding=15
        )

        self.window_id = self.canvas.create_window(
            (0, 0),
            window=self.frame,
            anchor="nw"
        )

        self.frame.bind(
            "<Configure>",
            self.perbarui_scroll
        )

        self.canvas.bind(
            "<Configure>",
            self.atur_lebar_frame
        )

        self.canvas.bind(
            "<Enter>",
            self.aktifkan_scroll
        )

        self.canvas.bind(
            "<Leave>",
            self.nonaktifkan_scroll
        )

        self.buat_judul()
        self.buat_form()
        self.buat_tabel()
        self.muat_riwayat()

    def perbarui_scroll(self, event=None):
        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def atur_lebar_frame(self, event):
        self.canvas.itemconfigure(
            self.window_id,
            width=event.width
        )

    def aktifkan_scroll(self, event=None):
        self.canvas.bind_all(
            "<MouseWheel>",
            self.scroll_halaman
        )

    def nonaktifkan_scroll(self, event=None):
        self.canvas.unbind_all("<MouseWheel>")

    def scroll_halaman(self, event):
        self.canvas.yview_scroll(
            int(-event.delta / 120),
            "units"
        )

    def buat_judul(self):
        ttk.Label(
            self.frame,
            text="Pembayaran Servis",
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", pady=(0, 12))

    def buat_form(self):
        form = ttk.LabelFrame(
            self.frame,
            text="Form Pembayaran",
            padding=12
        )
        form.pack(fill="x", pady=(0, 12))

        ttk.Label(
            form,
            text="ID Transaksi"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
            pady=6
        )

        self.input_transaksi = ttk.Entry(
            form,
            width=25
        )
        self.input_transaksi.grid(
            row=0,
            column=1,
            sticky="w",
            padx=5,
            pady=6
        )

        self.input_transaksi.bind(
            "<KeyRelease>",
            self.input_transaksi_berubah
        )

        ttk.Button(
            form,
            text="Hitung Tagihan",
            command=self.hitung_tagihan
        ).grid(
            row=0,
            column=2,
            padx=8
        )

        # Rincian tagihan
        rincian = ttk.LabelFrame(
            form,
            text="Rincian Biaya",
            padding=10
        )
        rincian.grid(
            row=1,
            column=0,
            columnspan=3,
            sticky="ew",
            padx=5,
            pady=10
        )

        ttk.Label(
            rincian,
            text="Biaya Layanan"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        self.label_layanan = ttk.Label(
            rincian,
            text="Rp 0"
        )
        self.label_layanan.grid(
            row=0,
            column=1,
            sticky="e",
            padx=5
        )

        ttk.Label(
            rincian,
            text="Biaya Sparepart"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        self.label_sparepart = ttk.Label(
            rincian,
            text="Rp 0"
        )
        self.label_sparepart.grid(
            row=1,
            column=1,
            sticky="e",
            padx=5
        )

        ttk.Separator(
            rincian,
            orient="horizontal"
        ).grid(
            row=2,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=6
        )

        ttk.Label(
            rincian,
            text="TOTAL TAGIHAN",
            font=("Segoe UI", 11, "bold")
        ).grid(
            row=3,
            column=0,
            sticky="w",
            padx=5,
            pady=5
        )

        self.label_total = ttk.Label(
            rincian,
            text="Rp 0",
            font=("Segoe UI", 12, "bold")
        )
        self.label_total.grid(
            row=3,
            column=1,
            sticky="e",
            padx=5
        )

        rincian.columnconfigure(1, weight=1)

        ttk.Label(
            form,
            text="Nominal Pembayaran"
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=5,
            pady=6
        )

        self.input_bayar = ttk.Entry(
            form,
            width=25
        )
        self.input_bayar.grid(
            row=2,
            column=1,
            sticky="w",
            padx=5,
            pady=6
        )

        ttk.Button(
            form,
            text="Proses Pembayaran",
            command=self.proses_pembayaran
        ).grid(
            row=2,
            column=2,
            padx=8
        )

        form.columnconfigure(1, weight=1)

    def buat_tabel(self):
        area = ttk.LabelFrame(
            self.frame,
            text="Riwayat Pembayaran",
            padding=8
        )
        area.pack(
            fill="both",
            expand=True,
            pady=(0, 10)
        )

        self.kolom = (
            "id_pembayaran",
            "nomor_transaksi",
            "total_tagihan",
            "nominal_bayar",
            "kembalian",
            "status",
            "tanggal_bayar"
        )

        self.tabel = ttk.Treeview(
            area,
            columns=self.kolom,
            show="headings",
            height=10
        )

        judul = {
            "id_pembayaran": ("ID", 50),
            "nomor_transaksi": ("Nomor Transaksi", 160),
            "total_tagihan": ("Total Tagihan", 120),
            "nominal_bayar": ("Nominal Bayar", 120),
            "kembalian": ("Kembalian", 120),
            "status": ("Status", 90),
            "tanggal_bayar": ("Tanggal Bayar", 160)
        }

        for key, (label, lebar) in judul.items():
            self.tabel.heading(
                key,
                text=label
            )
            self.tabel.column(
                key,
                width=lebar,
                minwidth=50
            )

        scrollbar = ttk.Scrollbar(
            area,
            orient="vertical",
            command=self.tabel.yview
        )

        self.tabel.configure(
            yscrollcommand=scrollbar.set
        )

        self.tabel.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        ttk.Button(
            area,
            text="Refresh Riwayat",
            command=self.muat_riwayat
        ).pack(
            anchor="e",
            pady=(8, 0)
        )

    @staticmethod
    def format_rupiah(nilai):
        nilai = Decimal(str(nilai))
        return "Rp " + f"{nilai:,.0f}".replace(",", ".")

    def reset_hasil_tagihan(self):
        self.id_transaksi = None
        self.total_tagihan = Decimal("0")

        self.label_layanan.config(text="Rp 0")
        self.label_sparepart.config(text="Rp 0")
        self.label_total.config(text="Rp 0")

    def input_transaksi_berubah(self, event=None):
        try:
            id_input = int(
                self.input_transaksi.get().strip()
            )
        except ValueError:
            self.reset_hasil_tagihan()
            return

        if id_input != self.id_transaksi:
            self.reset_hasil_tagihan()

    def hitung_tagihan(self):
        try:
            id_transaksi = int(
                self.input_transaksi.get().strip()
            )

            if id_transaksi <= 0:
                raise ValueError(
                    "ID transaksi harus lebih dari nol."
                )

            hasil = self.service.hitung_tagihan(
                id_transaksi
            )

            biaya_layanan = Decimal(
                str(hasil["biaya_layanan"])
            )

            biaya_sparepart = Decimal(
                str(hasil["biaya_sparepart"])
            )

            self.total_tagihan = Decimal(
                str(hasil["total_tagihan"])
            )

            self.id_transaksi = id_transaksi

            self.label_layanan.config(
                text=self.format_rupiah(biaya_layanan)
            )

            self.label_sparepart.config(
                text=self.format_rupiah(biaya_sparepart)
            )

            self.label_total.config(
                text=self.format_rupiah(self.total_tagihan)
            )

        except (ValueError, InvalidOperation) as error:
            self.reset_hasil_tagihan()

            messagebox.showwarning(
                "Input Tidak Valid",
                str(error)
            )

        except Exception as error:
            self.reset_hasil_tagihan()

            messagebox.showerror(
                "Gagal Menghitung Tagihan",
                str(error)
            )

    def proses_pembayaran(self):
        try:
            id_input = int(
                self.input_transaksi.get().strip()
            )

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
                nominal
            )

            messagebox.showinfo(
                "Pembayaran Berhasil",
                "Pembayaran berhasil disimpan.\n\n"
                f"Total tagihan: "
                f"{self.format_rupiah(pembayaran.total_tagihan)}\n"
                f"Dibayar: "
                f"{self.format_rupiah(pembayaran.nominal_bayar)}\n"
                f"Kembalian: "
                f"{self.format_rupiah(pembayaran.kembalian)}"
            )

            self.bersihkan_form()
            self.muat_riwayat()

        except (InvalidOperation, ValueError) as error:
            messagebox.showwarning(
                "Input Tidak Valid",
                str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "Pembayaran Gagal",
                str(error)
            )

    def muat_riwayat(self):
        try:
            self.tabel.delete(
                *self.tabel.get_children()
            )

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
                        data.get("tanggal_bayar", "")
                    )
                )

        except Exception as error:
            messagebox.showerror(
                "Gagal Memuat Riwayat",
                str(error)
            )

    def bersihkan_form(self):
        self.reset_hasil_tagihan()

        self.input_transaksi.delete(0, "end")
        self.input_bayar.delete(0, "end")
