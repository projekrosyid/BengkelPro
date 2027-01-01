import tkinter as tk
from tkinter import ttk, messagebox

from services.transaksi_service import TransaksiService


class TransaksiPage:
    def __init__(self, parent):
        self.parent = parent
        self.service = TransaksiService()
        self.id_terpilih = None
        self.status_terpilih = None

        # Container utama
        self.container = ttk.Frame(parent)
        self.container.pack(fill="both", expand=True)

        # Canvas dan scrollbar halaman
        self.canvas = tk.Canvas(
            self.container,
            highlightthickness=0,
        )
        self.scrollbar_halaman = ttk.Scrollbar(
            self.container,
            orient="vertical",
            command=self.canvas.yview,
        )

        self.canvas.configure(
            yscrollcommand=self.scrollbar_halaman.set
        )

        self.scrollbar_halaman.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # Frame yang berisi seluruh komponen halaman
        self.frame = ttk.Frame(self.canvas, padding=15)

        self.window_frame = self.canvas.create_window(
            (0, 0),
            window=self.frame,
            anchor="nw",
        )

        self.frame.bind(
            "<Configure>",
            self.perbarui_area_scroll,
        )

        self.canvas.bind(
            "<Configure>",
            self.atur_lebar_frame,
        )

        # Scroll mouse menggunakan roda mouse
        self.canvas.bind_all(
            "<MouseWheel>",
            self.scroll_mouse,
        )

        self.canvas.bind_all(
            "<Button-4>",
            self.scroll_mouse_linux,
        )

        self.canvas.bind_all(
            "<Button-5>",
            self.scroll_mouse_linux,
        )

        self.container.bind(
            "<Destroy>",
            self.hapus_binding_scroll,
        )

        self.buat_judul()
        self.buat_form_pendaftaran()
        self.buat_tabel()
        self.buat_form_tindakan()
        self.buat_detail_transaksi()
        self.muat_data()

    def perbarui_area_scroll(self, event=None):
        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def atur_lebar_frame(self, event):
        self.canvas.itemconfigure(
            self.window_frame,
            width=event.width,
        )

    def scroll_mouse(self, event):
        try:
            x = self.canvas.winfo_pointerx()
            y = self.canvas.winfo_pointery()

            kiri = self.canvas.winfo_rootx()
            atas = self.canvas.winfo_rooty()
            kanan = kiri + self.canvas.winfo_width()
            bawah = atas + self.canvas.winfo_height()

            if kiri <= x <= kanan and atas <= y <= bawah:
                self.canvas.yview_scroll(
                    int(-1 * (event.delta / 120)),
                    "units",
                )
        except tk.TclError:
            pass

    def scroll_mouse_linux(self, event):
        try:
            x = self.canvas.winfo_pointerx()
            y = self.canvas.winfo_pointery()

            kiri = self.canvas.winfo_rootx()
            atas = self.canvas.winfo_rooty()
            kanan = kiri + self.canvas.winfo_width()
            bawah = atas + self.canvas.winfo_height()

            if kiri <= x <= kanan and atas <= y <= bawah:
                if event.num == 4:
                    self.canvas.yview_scroll(-1, "units")
                elif event.num == 5:
                    self.canvas.yview_scroll(1, "units")
        except tk.TclError:
            pass

    def hapus_binding_scroll(self, event):
        if event.widget == self.container:
            try:
                self.canvas.unbind_all("<MouseWheel>")
                self.canvas.unbind_all("<Button-4>")
                self.canvas.unbind_all("<Button-5>")
            except tk.TclError:
                pass

    def buat_judul(self):
        ttk.Label(
            self.frame,
            text="Transaksi Servis",
            font=("Segoe UI", 18, "bold"),
        ).pack(anchor="w", pady=(0, 12))

    def buat_form_pendaftaran(self):
        form = ttk.LabelFrame(
            self.frame,
            text="Pendaftaran Servis",
            padding=10,
        )
        form.pack(fill="x", pady=(0, 10))

        self.input_pelanggan = ttk.Entry(form, width=18)
        self.input_motor = ttk.Entry(form, width=18)
        self.input_mekanik = ttk.Entry(form, width=18)
        self.input_keluhan = ttk.Entry(form, width=40)

        fields = (
            ("ID Pelanggan (angka)", self.input_pelanggan),
            ("ID Motor (angka)", self.input_motor),
            ("ID Mekanik (opsional)", self.input_mekanik),
            ("Keluhan", self.input_keluhan),
        )

        for index, (label, widget) in enumerate(fields):
            kolom = index * 2

            ttk.Label(
                form,
                text=label,
            ).grid(
                row=0,
                column=kolom,
                sticky="w",
                padx=5,
                pady=5,
            )

            widget.grid(
                row=1,
                column=kolom,
                sticky="ew",
                padx=5,
                pady=5,
            )

        ttk.Button(
            form,
            text="Daftarkan Servis",
            command=self.tambah_transaksi,
        ).grid(row=1, column=8, padx=8)

    def buat_tabel(self):
        area = ttk.LabelFrame(
            self.frame,
            text="Daftar Antrean dan Transaksi",
            padding=8,
        )
        area.pack(fill="both", expand=True, pady=(0, 10))

        self.kolom = (
            "id",
            "nomor",
            "antrean",
            "pelanggan",
            "motor",
            "mekanik",
            "keluhan",
            "status",
        )

        self.tabel = ttk.Treeview(
            area,
            columns=self.kolom,
            show="headings",
            height=9,
        )

        judul = {
            "id": ("ID", 45),
            "nomor": ("Nomor Transaksi", 150),
            "antrean": ("Antrean", 75),
            "pelanggan": ("Pelanggan", 130),
            "motor": ("Motor", 120),
            "mekanik": ("Mekanik", 120),
            "keluhan": ("Keluhan", 180),
            "status": ("Status", 130),
        }

        for key, (label, lebar) in judul.items():
            self.tabel.heading(key, text=label)
            self.tabel.column(
                key,
                width=lebar,
                minwidth=45,
            )

        scrollbar = ttk.Scrollbar(
            area,
            orient="vertical",
            command=self.tabel.yview,
        )

        self.tabel.configure(
            yscrollcommand=scrollbar.set
        )

        self.tabel.pack(
            side="left",
            fill="both",
            expand=True,
        )

        scrollbar.pack(side="right", fill="y")

        self.tabel.bind(
            "<<TreeviewSelect>>",
            self.pilih_transaksi,
        )

        ttk.Button(
            area,
            text="Refresh",
            command=self.muat_data,
        ).pack(anchor="e", pady=(6, 0))

    def buat_form_tindakan(self):
        area = ttk.LabelFrame(
            self.frame,
            text="Pemeriksaan dan Pengerjaan",
            padding=10,
        )
        area.pack(fill="x")

        self.input_pemeriksaan = ttk.Entry(
            area,
            width=45,
        )

        self.input_pengerjaan = ttk.Entry(
            area,
            width=45,
        )

        ttk.Label(
            area,
            text="Hasil Pemeriksaan",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
            pady=5,
        )

        self.input_pemeriksaan.grid(
            row=0,
            column=1,
            sticky="ew",
            padx=5,
            pady=5,
        )

        ttk.Label(
            area,
            text="Hasil Pengerjaan",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=5,
            pady=5,
        )

        self.input_pengerjaan.grid(
            row=1,
            column=1,
            sticky="ew",
            padx=5,
            pady=5,
        )

        tombol = ttk.Frame(area)
        tombol.grid(
            row=0,
            column=2,
            rowspan=2,
            padx=10,
            sticky="ns",
        )

        ttk.Button(
            tombol,
            text="Mulai Pemeriksaan",
            command=self.mulai_pemeriksaan,
        ).pack(fill="x", pady=2)

        ttk.Button(
            tombol,
            text="Simpan Pemeriksaan",
            command=self.simpan_pemeriksaan,
        ).pack(fill="x", pady=2)

        ttk.Button(
            tombol,
            text="Setujui Pengerjaan",
            command=self.setujui_pengerjaan,
        ).pack(fill="x", pady=2)

        ttk.Button(
            tombol,
            text="Simpan Hasil Servis",
            command=self.simpan_pengerjaan,
        ).pack(fill="x", pady=2)

        ttk.Button(
            tombol,
            text="Tandai Selesai",
            command=self.tandai_selesai,
        ).pack(fill="x", pady=2)

        area.columnconfigure(1, weight=1)

    def buat_detail_transaksi(self):
        area = ttk.LabelFrame(
            self.frame,
            text="Detail Layanan dan Sparepart",
            padding=10,
        )
        area.pack(fill="x", pady=(10, 0))

        form = ttk.Frame(area)
        form.pack(fill="x")

        ttk.Label(
            form,
            text="ID Layanan",
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=5,
            pady=4,
        )

        self.input_layanan = ttk.Entry(
            form,
            width=12,
        )
        self.input_layanan.grid(
            row=0,
            column=1,
            sticky="w",
            padx=5,
            pady=4,
        )

        ttk.Label(
            form,
            text="Jumlah",
        ).grid(
            row=0,
            column=2,
            sticky="w",
            padx=5,
            pady=4,
        )

        self.input_jumlah_layanan = ttk.Entry(
            form,
            width=10,
        )
        self.input_jumlah_layanan.grid(
            row=0,
            column=3,
            sticky="w",
            padx=5,
            pady=4,
        )

        ttk.Button(
            form,
            text="Tambah Layanan",
            command=self.tambah_layanan,
        ).grid(row=0, column=4, padx=8)

        ttk.Label(
            form,
            text="ID Sparepart",
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=5,
            pady=4,
        )

        self.input_sparepart = ttk.Entry(
            form,
            width=12,
        )
        self.input_sparepart.grid(
            row=1,
            column=1,
            sticky="w",
            padx=5,
            pady=4,
        )

        ttk.Label(
            form,
            text="Jumlah",
        ).grid(
            row=1,
            column=2,
            sticky="w",
            padx=5,
            pady=4,
        )

        self.input_jumlah_sparepart = ttk.Entry(
            form,
            width=10,
        )
        self.input_jumlah_sparepart.grid(
            row=1,
            column=3,
            sticky="w",
            padx=5,
            pady=4,
        )

        ttk.Button(
            form,
            text="Gunakan Sparepart",
            command=self.gunakan_sparepart,
        ).grid(row=1, column=4, padx=8)

        tabel_area = ttk.Frame(area)
        tabel_area.pack(fill="x", pady=(8, 0))

        self.kolom_detail = (
            "jenis",
            "nama",
            "jumlah",
            "harga_saat_transaksi",
            "subtotal",
        )

        self.tabel_detail = ttk.Treeview(
            tabel_area,
            columns=self.kolom_detail,
            show="headings",
            height=5,
        )

        judul_detail = {
            "jenis": ("Jenis", 100),
            "nama": ("Nama", 220),
            "jumlah": ("Jumlah", 70),
            "harga_saat_transaksi": ("Harga", 120),
            "subtotal": ("Subtotal", 120),
        }

        for key, (label, lebar) in judul_detail.items():
            self.tabel_detail.heading(
                key,
                text=label,
            )
            self.tabel_detail.column(
                key,
                width=lebar,
                minwidth=60,
            )

        scrollbar = ttk.Scrollbar(
            tabel_area,
            orient="vertical",
            command=self.tabel_detail.yview,
        )

        self.tabel_detail.configure(
            yscrollcommand=scrollbar.set
        )

        self.tabel_detail.pack(
            side="left",
            fill="x",
            expand=True,
        )

        scrollbar.pack(side="right", fill="y")

    def tambah_transaksi(self):
        try:
            id_pelanggan = self.parse_bilangan_positif(
                self.input_pelanggan.get().strip(),
                "ID Pelanggan",
            )
            id_motor = self.parse_bilangan_positif(
                self.input_motor.get().strip(),
                "ID Motor",
            )
            id_mekanik = self.input_mekanik.get().strip() or None
            keluhan = self.input_keluhan.get().strip()

            if id_mekanik is not None:
                id_mekanik = self.parse_bilangan_positif(
                    id_mekanik,
                    "ID Mekanik",
                )

            if not keluhan:
                raise ValueError("Keluhan harus diisi.")

            self.service.tambah(
                id_pelanggan,
                id_motor,
                keluhan,
                id_mekanik,
            )

            messagebox.showinfo(
                "Berhasil",
                "Pendaftaran servis berhasil dibuat.",
            )

            self.input_pelanggan.delete(0, "end")
            self.input_motor.delete(0, "end")
            self.input_mekanik.delete(0, "end")
            self.input_keluhan.delete(0, "end")

            self.muat_data()

        except Exception as error:
            messagebox.showerror(
                "Gagal Mendaftarkan Servis",
                str(error),
            )

    def muat_data(self):
        try:
            self.tabel.delete(*self.tabel.get_children())

            self.id_terpilih = None
            self.status_terpilih = None

            self.tabel_detail.delete(
                *self.tabel_detail.get_children()
            )

            daftar = self.service.tampil_semua()

            for data in daftar:
                self.tabel.insert(
                    "",
                    "end",
                    values=(
                        data.get("id_transaksi", data.get("id", "")),
                        data.get("nomor_transaksi", ""),
                        data.get("nomor_antrean", ""),
                        data.get("nama_pelanggan", ""),
                        data.get("nomor_polisi", ""),
                        data.get("nama_mekanik", ""),
                        data.get("keluhan", ""),
                        data.get("status", ""),
                    ),
                )

        except Exception as error:
            messagebox.showerror(
                "Gagal Memuat Transaksi",
                str(error),
            )

    def pilih_transaksi(self, event=None):
        pilihan = self.tabel.selection()

        if not pilihan:
            return

        data = self.tabel.item(
            pilihan[0],
            "values",
        )

        self.id_terpilih = int(data[0])
        self.status_terpilih = data[7]

        self.muat_detail()

    def pastikan_transaksi_dipilih(self):
        if self.id_terpilih is None:
            messagebox.showwarning(
                "Peringatan",
                "Pilih transaksi dari tabel terlebih dahulu.",
            )
            return False

        return True

    def pastikan_dalam_pengerjaan(self):
        if not self.pastikan_transaksi_dipilih():
            return False

        if self.status_terpilih != "Dalam Pengerjaan":
            messagebox.showwarning(
                "Peringatan",
                "Transaksi harus berstatus Dalam Pengerjaan.",
            )
            return False

        return True

    @staticmethod
    def parse_bilangan_positif(nilai, label):
        try:
            angka = int(nilai)
        except ValueError:
            raise ValueError(
                f"{label} harus berupa bilangan bulat."
            )

        if angka <= 0:
            raise ValueError(
                f"{label} harus lebih dari nol."
            )

        return angka

    def tambah_layanan(self):
        if not self.pastikan_dalam_pengerjaan():
            return

        try:
            id_layanan = self.parse_bilangan_positif(
                self.input_layanan.get().strip(),
                "ID Layanan",
            )

            jumlah = self.parse_bilangan_positif(
                self.input_jumlah_layanan.get().strip(),
                "Jumlah layanan",
            )

            subtotal = self.service.tambah_detail_layanan(
                self.id_terpilih,
                id_layanan,
                jumlah,
            )

            messagebox.showinfo(
                "Berhasil",
                f"Layanan berhasil ditambahkan.\nSubtotal: {subtotal}",
            )

            self.input_layanan.delete(0, "end")
            self.input_jumlah_layanan.delete(0, "end")

            self.muat_detail()

        except Exception as error:
            messagebox.showerror(
                "Gagal Menambah Layanan",
                str(error),
            )

    def gunakan_sparepart(self):
        if not self.pastikan_dalam_pengerjaan():
            return

        try:
            id_sparepart = self.parse_bilangan_positif(
                self.input_sparepart.get().strip(),
                "ID Sparepart",
            )

            jumlah = self.parse_bilangan_positif(
                self.input_jumlah_sparepart.get().strip(),
                "Jumlah sparepart",
            )

            subtotal = self.service.tambah_detail_sparepart(
                self.id_terpilih,
                id_sparepart,
                jumlah,
            )

            messagebox.showinfo(
                "Berhasil",
                f"Sparepart berhasil digunakan.\nSubtotal: {subtotal}",
            )

            self.input_sparepart.delete(0, "end")
            self.input_jumlah_sparepart.delete(0, "end")

            self.muat_detail()

        except Exception as error:
            messagebox.showerror(
                "Gagal Menggunakan Sparepart",
                str(error),
            )

    def muat_detail(self):
        if self.id_terpilih is None:
            return

        try:
            self.tabel_detail.delete(
                *self.tabel_detail.get_children()
            )

            detail = self.service.tampil_detail(
                self.id_terpilih
            )

            for data in detail:
                self.tabel_detail.insert(
                    "",
                    "end",
                    values=(
                        data.get("jenis", ""),
                        data.get("nama", ""),
                        data.get("jumlah", ""),
                        data.get("harga_saat_transaksi", ""),
                        data.get("subtotal", ""),
                    ),
                )

        except Exception as error:
            messagebox.showerror(
                "Gagal Memuat Detail",
                str(error),
            )

    def mulai_pemeriksaan(self):
        if not self.pastikan_transaksi_dipilih():
            return

        try:
            self.service.ubah_status(
                self.id_terpilih,
                "Diperiksa",
            )

            messagebox.showinfo(
                "Berhasil",
                "Status transaksi diubah menjadi Diperiksa.",
            )

            self.muat_data()

        except Exception as error:
            messagebox.showerror("Gagal", str(error))

    def simpan_pemeriksaan(self):
        if not self.pastikan_transaksi_dipilih():
            return

        hasil = self.input_pemeriksaan.get().strip()

        if not hasil:
            messagebox.showwarning(
                "Peringatan",
                "Hasil pemeriksaan harus diisi.",
            )
            return

        try:
            self.service.catat_pemeriksaan_dan_menunggu_persetujuan(
                self.id_terpilih,
                hasil,
            )

            messagebox.showinfo(
                "Berhasil",
                "Hasil pemeriksaan disimpan. "
                "Transaksi menunggu persetujuan pengerjaan.",
            )

            self.input_pemeriksaan.delete(0, "end")
            self.muat_data()

        except Exception as error:
            messagebox.showerror("Gagal", str(error))

    def setujui_pengerjaan(self):
        if not self.pastikan_transaksi_dipilih():
            return

        try:
            self.service.ubah_status(
                self.id_terpilih,
                "Dalam Pengerjaan",
            )

            messagebox.showinfo(
                "Berhasil",
                "Transaksi masuk ke tahap pengerjaan.",
            )

            self.muat_data()

        except Exception as error:
            messagebox.showerror("Gagal", str(error))

    def simpan_pengerjaan(self):
        if not self.pastikan_transaksi_dipilih():
            return

        hasil = self.input_pengerjaan.get().strip()

        if not hasil:
            messagebox.showwarning(
                "Peringatan",
                "Hasil pengerjaan harus diisi.",
            )
            return

        try:
            self.service.catat_pengerjaan(
                self.id_terpilih,
                hasil,
            )

            messagebox.showinfo(
                "Berhasil",
                "Hasil pengerjaan berhasil disimpan.",
            )

            self.input_pengerjaan.delete(0, "end")
            self.muat_data()

        except Exception as error:
            messagebox.showerror("Gagal", str(error))

    def tandai_selesai(self):
        if not self.pastikan_transaksi_dipilih():
            return

        konfirmasi = messagebox.askyesno(
            "Konfirmasi",
            "Tandai pengerjaan servis ini sudah selesai?",
        )

        if not konfirmasi:
            return

        try:
            self.service.ubah_status(
                self.id_terpilih,
                "Selesai",
            )

            messagebox.showinfo(
                "Berhasil",
                "Servis selesai. Silakan lanjutkan ke menu Pembayaran.",
            )

            self.muat_data()

        except Exception as error:
            messagebox.showerror("Gagal", str(error))
