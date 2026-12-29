
import tkinter as tk
from tkinter import ttk
from services.laporan_service import LaporanService

class Dashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("BengkelPro - Sistem Manajemen Bengkel")
        self.root.geometry("1200x720")
        self.root.minsize(950, 600)

        self.WARNA_SIDEBAR = "#172033"
        self.WARNA_UTAMA = "#2563EB"
        self.WARNA_BG = "#F1F5F9"
        self.WARNA_TEKS = "#1E293B"

        self.halaman_aktif = None

        self.setup_style()
        self.setup_layout()
        self.tampilkan_dashboard()

    def setup_style(self):
        style = ttk.Style()

        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground=self.WARNA_TEKS,
            rowheight=30,
            fieldbackground="white"
        )

        style.configure(
            "Treeview.Heading",
            background="#E2E8F0",
            foreground=self.WARNA_TEKS,
            font=("Segoe UI", 10, "bold")
        )

    def setup_layout(self):
        self.root.configure(bg=self.WARNA_BG)

        # Sidebar
        self.sidebar = tk.Frame(
            self.root,
            bg=self.WARNA_SIDEBAR,
            width=230
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Area utama
        self.area_utama = tk.Frame(
            self.root,
            bg=self.WARNA_BG
        )
        self.area_utama.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.buat_sidebar()

    def buat_sidebar(self):
        logo = tk.Label(
            self.sidebar,
            text="BENGKELPRO",
            bg=self.WARNA_SIDEBAR,
            fg="white",
            font=("Segoe UI", 18, "bold"),
            pady=25
        )
        logo.pack(fill="x")

        tk.Label(
            self.sidebar,
            text="SISTEM MANAJEMEN BENGKEL",
            bg=self.WARNA_SIDEBAR,
            fg="#94A3B8",
            font=("Segoe UI", 8)
        ).pack(pady=(0, 20))

        self.tambah_judul_menu("MENU UTAMA")

        self.tambah_tombol_menu(
            "Dashboard", self.tampilkan_dashboard
        )

        self.tambah_judul_menu("MASTER DATA")

        self.tambah_tombol_menu(
            "Pelanggan", lambda: self.buka_halaman("Pelanggan")
        )
        self.tambah_tombol_menu(
            "Motor", lambda: self.buka_halaman("Motor")
        )
        self.tambah_tombol_menu(
            "Mekanik", lambda: self.buka_halaman("Mekanik")
        )
        self.tambah_tombol_menu(
            "Sparepart", lambda: self.buka_halaman("Sparepart")
        )
        self.tambah_tombol_menu(
            "Layanan Servis", lambda: self.buka_halaman("Layanan Servis")
        )
        self.tambah_tombol_menu(
            "Supplier", lambda: self.buka_halaman("Supplier")
        )

        self.tambah_judul_menu("TRANSAKSI")

        self.tambah_tombol_menu(
            "Transaksi Servis",
            lambda: self.buka_halaman("Transaksi Servis")
        )
        self.tambah_tombol_menu(
            "Pembayaran",
            lambda: self.buka_halaman("Pembayaran")
        )
        self.tambah_tombol_menu(
            "Riwayat Servis",
            lambda: self.buka_halaman("Riwayat Servis")
        )

        self.tambah_judul_menu("LAINNYA")

        self.tambah_tombol_menu(
            "Laporan",
            lambda: self.buka_halaman("Laporan")
        )

        tk.Frame(
            self.sidebar,
            bg=self.WARNA_SIDEBAR
        ).pack(fill="both", expand=True)

        tk.Label(
            self.sidebar,
            text="BengkelPro v1.0",
            bg=self.WARNA_SIDEBAR,
            fg="#94A3B8",
            font=("Segoe UI", 9),
            pady=15
        ).pack(fill="x")

    def tambah_judul_menu(self, teks):
        tk.Label(
            self.sidebar,
            text=teks,
            bg=self.WARNA_SIDEBAR,
            fg="#64748B",
            font=("Segoe UI", 8, "bold"),
            anchor="w",
            padx=18,
            pady=10
        ).pack(fill="x")

    def tambah_tombol_menu(self, teks, perintah):
        tombol = tk.Button(
            self.sidebar,
            text="   " + teks,
            command=perintah,
            bg=self.WARNA_SIDEBAR,
            fg="#E2E8F0",
            activebackground="#334155",
            activeforeground="white",
            relief="flat",
            bd=0,
            anchor="w",
            font=("Segoe UI", 10),
            padx=15,
            pady=9,
            cursor="hand2"
        )
        tombol.pack(fill="x", padx=8, pady=1)

    def bersihkan_area(self):
        for widget in self.area_utama.winfo_children():
            widget.destroy()

    def buat_header(self, judul, deskripsi):
        header = tk.Frame(
            self.area_utama,
            bg="white",
            height=85
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text=judul,
            bg="white",
            fg=self.WARNA_TEKS,
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=25, pady=(15, 2))

        tk.Label(
            header,
            text=deskripsi,
            bg="white",
            fg="#64748B",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=25)

    def buat_kartu(self, parent, judul, nilai, keterangan):
        kartu = tk.Frame(
            parent,
            bg="white",
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )

        tk.Label(
            kartu,
            text=judul,
            bg="white",
            fg="#64748B",
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=18, pady=(15, 5))

        tk.Label(
            kartu,
            text=nilai,
            bg="white",
            fg=self.WARNA_TEKS,
            font=("Segoe UI", 23, "bold")
        ).pack(anchor="w", padx=18)

        tk.Label(
            kartu,
            text=keterangan,
            bg="white",
            fg="#94A3B8",
            font=("Segoe UI", 9)
        ).pack(anchor="w", padx=18, pady=(3, 15))

        return kartu

    def tampilkan_dashboard(self):
        self.bersihkan_area()

        frame = ttk.Frame(self.area_utama, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Label(
            frame,
            text="Dashboard BengkelPro",
            font=("Segoe UI", 20, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            frame,
            text="Ringkasan informasi pelayanan bengkel sepeda motor.",
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(3, 20))

        try:
            data = LaporanService().statistik_dashboard()

            def rupiah(nilai):
                return "Rp " + f"{nilai:,.0f}".replace(",", ".")

            daftar_kartu = [
                ("Total Pelanggan", data["pelanggan"]),
                ("Total Motor", data["motor"]),
                ("Mekanik Aktif", data["mekanik"]),
                ("Transaksi Aktif", data["transaksi_aktif"]),
                ("Servis Hari Ini", data["servis_hari_ini"]),
                ("Total Pendapatan", rupiah(data["pendapatan"])),
            ]

            area_kartu = ttk.Frame(frame)
            area_kartu.pack(fill="x")

            for indeks, (judul, nilai) in enumerate(daftar_kartu):
                baris = indeks // 3
                kolom = indeks % 3

                kartu = ttk.LabelFrame(
                    area_kartu,
                    text=judul,
                    padding=15,
                )
                kartu.grid(
                    row=baris,
                    column=kolom,
                    sticky="nsew",
                    padx=7,
                    pady=7,
                )

                ttk.Label(
                    kartu,
                    text=str(nilai),
                    font=("Segoe UI", 17, "bold"),
                ).pack(anchor="w")

            for kolom in range(3):
                area_kartu.columnconfigure(kolom, weight=1)

            ttk.Label(
                frame,
                text="Sistem Informasi Manajemen BengkelPro",
                font=("Segoe UI", 10),
            ).pack(anchor="w", pady=(25, 0))

        except Exception as error:
            ttk.Label(
                frame,
                text=f"Gagal mengambil statistik database: {error}",
                foreground="red",
                wraplength=650,
            ).pack(anchor="w", pady=20)

    def buka_halaman(self, nama_halaman):
        self.bersihkan_area()

        menu_master = [
            "Pelanggan",
            "Motor",
            "Mekanik",
            "Sparepart",
            "Layanan Servis",
            "Supplier",
        ]

        if nama_halaman in menu_master:
            from gui.master_data import MasterDataPage

            MasterDataPage(self.area_utama, nama_halaman)

        elif nama_halaman == "Dashboard":
            self.tampilkan_dashboard()

        elif nama_halaman == "Transaksi Servis":
            from gui.transaksi_page import TransaksiPage

            TransaksiPage(self.area_utama)

        elif nama_halaman == "Pembayaran":
            from gui.pembayaran_page import PembayaranPage

            PembayaranPage(self.area_utama)

        elif nama_halaman == "Riwayat Servis":
            from gui.riwayat_page import RiwayatPage

            RiwayatPage(self.area_utama)

        elif nama_halaman == "Laporan":
            from gui.laporan_page import LaporanPage

            LaporanPage(self.area_utama)

        else:
            self.buat_header(nama_halaman)

            ttk.Label(
                self.area_utama,
                text=f"Halaman {nama_halaman} belum dibuat.",
                font=("Segoe UI", 12),
            ).pack(anchor="w", padx=15, pady=20)