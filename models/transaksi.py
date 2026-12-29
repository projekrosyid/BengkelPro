
from decimal import Decimal


class TransaksiServis:
    STATUS_VALID = [
        "Menunggu",
        "Diperiksa",
        "Menunggu Persetujuan",
        "Dalam Pengerjaan",
        "Selesai",
        "Lunas",
        "Dibatalkan"
    ]

    ALUR_STATUS = {
        "Menunggu": ["Diperiksa", "Dibatalkan"],
        "Diperiksa": ["Menunggu Persetujuan", "Dibatalkan"],
        "Menunggu Persetujuan": ["Dalam Pengerjaan", "Dibatalkan"],
        "Dalam Pengerjaan": ["Selesai", "Dibatalkan"],
        "Selesai": ["Lunas"],
        "Lunas": [],
        "Dibatalkan": []
    }

    def __init__(
        self,
        id_transaksi,
        nomor_transaksi,
        nomor_antrean,
        tanggal,
        id_pelanggan,
        id_motor,
        id_mekanik,
        keluhan,
        hasil_pemeriksaan=None,
        hasil_pengerjaan=None,
        status="Menunggu",
        motor=None,
        mekanik=None,
    ):
        if status not in self.STATUS_VALID:
            raise ValueError("Status transaksi tidak valid")

        if motor is not None:
            if motor.id_motor != id_motor:
                raise ValueError("ID motor dan objek motor tidak konsisten.")
            if motor.id_pelanggan != id_pelanggan:
                raise ValueError(
                    "ID pelanggan dan objek motor tidak konsisten."
                )

        if mekanik is not None:
            if id_mekanik is None or mekanik.id_mekanik != id_mekanik:
                raise ValueError(
                    "ID mekanik dan objek mekanik tidak konsisten."
                )

        self.__id_transaksi = id_transaksi
        self.__nomor_transaksi = nomor_transaksi
        self.__nomor_antrean = nomor_antrean
        self.__tanggal = tanggal
        self.__id_pelanggan = id_pelanggan
        self.__id_motor = id_motor
        self.__id_mekanik = id_mekanik
        self.__keluhan = keluhan
        self.__hasil_pemeriksaan = hasil_pemeriksaan
        self.__hasil_pengerjaan = hasil_pengerjaan
        self.__status = status
        self.__motor = motor
        self.__mekanik = mekanik
        self.__detail_layanan = []
        self.__detail_sparepart = []

    @property
    def id_transaksi(self):
        return self.__id_transaksi

    @property
    def nomor_transaksi(self):
        return self.__nomor_transaksi

    @property
    def nomor_antrean(self):
        return self.__nomor_antrean

    @property
    def tanggal(self):
        return self.__tanggal

    @property
    def id_pelanggan(self):
        return self.__id_pelanggan

    @property
    def id_motor(self):
        return self.__id_motor

    @property
    def id_mekanik(self):
        return self.__id_mekanik

    @property
    def keluhan(self):
        return self.__keluhan

    @property
    def hasil_pemeriksaan(self):
        return self.__hasil_pemeriksaan

    @property
    def hasil_pengerjaan(self):
        return self.__hasil_pengerjaan

    @property
    def status(self):
        return self.__status

    @property
    def motor(self):
        return self.__motor

    @property
    def mekanik(self):
        return self.__mekanik

    @property
    def detail_layanan(self):
        return tuple(self.__detail_layanan)

    @property
    def detail_sparepart(self):
        return tuple(self.__detail_sparepart)

    def tambah_detail_layanan(self, detail):
        self.__detail_layanan.append(detail)

    def tambah_detail_sparepart(self, detail):
        self.__detail_sparepart.append(detail)

    def ubah_status(self, status_baru):
        if status_baru not in self.STATUS_VALID:
            raise ValueError("Status transaksi tidak valid")

        status_berikutnya = self.ALUR_STATUS[self.__status]

        if status_baru not in status_berikutnya:
            raise ValueError(
                f"Status tidak dapat diubah dari "
                f"{self.__status} menjadi {status_baru}"
            )

        self.__status = status_baru

    def catat_pemeriksaan(self, hasil):
        if self.__status != "Diperiksa":
            raise ValueError("Transaksi belum dalam tahap pemeriksaan")

        if not hasil.strip():
            raise ValueError("Hasil pemeriksaan tidak boleh kosong")

        self.__hasil_pemeriksaan = hasil

    def catat_pengerjaan(self, hasil):
        if self.__status != "Dalam Pengerjaan":
            raise ValueError("Transaksi belum dalam tahap pengerjaan")

        if not hasil.strip():
            raise ValueError("Hasil pengerjaan tidak boleh kosong")

        self.__hasil_pengerjaan = hasil

    def get_info(self):
        return {
            "id_transaksi": self.__id_transaksi,
            "nomor_transaksi": self.__nomor_transaksi,
            "nomor_antrean": self.__nomor_antrean,
            "tanggal": self.__tanggal,
            "id_pelanggan": self.__id_pelanggan,
            "id_motor": self.__id_motor,
            "id_mekanik": self.__id_mekanik,
            "keluhan": self.__keluhan,
            "hasil_pemeriksaan": self.__hasil_pemeriksaan,
            "hasil_pengerjaan": self.__hasil_pengerjaan,
            "status": self.__status,
            "motor": (
                self.__motor.get_info()
                if self.__motor is not None
                else None
            ),
            "mekanik": (
                self.__mekanik.get_info()
                if self.__mekanik is not None
                else None
            ),
            "detail_layanan": [
                detail.get_info()
                for detail in self.__detail_layanan
            ],
            "detail_sparepart": [
                detail.get_info()
                for detail in self.__detail_sparepart
            ],
        }


class DetailLayanan:
    def __init__(
        self, id_detail, id_transaksi,
        id_layanan, jumlah, harga_saat_transaksi
    ):
        if jumlah <= 0:
            raise ValueError("Jumlah layanan harus lebih dari nol")

        if harga_saat_transaksi < 0:
            raise ValueError("Harga tidak boleh negatif")

        self.__id_detail = id_detail
        self.__id_transaksi = id_transaksi
        self.__id_layanan = id_layanan
        self.__jumlah = jumlah
        self.__harga = Decimal(str(harga_saat_transaksi))

    @property
    def subtotal(self):
        return self.__harga * self.__jumlah

    def get_info(self):
        return {
            "id_detail": self.__id_detail,
            "id_transaksi": self.__id_transaksi,
            "id_layanan": self.__id_layanan,
            "jumlah": self.__jumlah,
            "harga_saat_transaksi": self.__harga,
            "subtotal": self.subtotal
        }


class DetailSparepart:
    def __init__(
        self, id_detail, id_transaksi,
        id_sparepart, jumlah, harga_saat_transaksi
    ):
        if jumlah <= 0:
            raise ValueError("Jumlah sparepart harus lebih dari nol")

        if harga_saat_transaksi < 0:
            raise ValueError("Harga tidak boleh negatif")

        self.__id_detail = id_detail
        self.__id_transaksi = id_transaksi
        self.__id_sparepart = id_sparepart
        self.__jumlah = jumlah
        self.__harga = Decimal(str(harga_saat_transaksi))

    @property
    def subtotal(self):
        return self.__harga * self.__jumlah

    def get_info(self):
        return {
            "id_detail": self.__id_detail,
            "id_transaksi": self.__id_transaksi,
            "id_sparepart": self.__id_sparepart,
            "jumlah": self.__jumlah,
            "harga_saat_transaksi": self.__harga,
            "subtotal": self.subtotal
        }
