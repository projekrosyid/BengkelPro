
from decimal import Decimal
from datetime import datetime


class Pembayaran:
    def __init__(
        self,
        id_pembayaran,
        id_transaksi,
        total_tagihan,
        nominal_bayar,
        kembalian,
        status="Lunas",
        tanggal_bayar=None
    ):
        self.__id_pembayaran = id_pembayaran
        self.__id_transaksi = id_transaksi
        self.__total_tagihan = Decimal(str(total_tagihan))
        self.__nominal_bayar = Decimal(str(nominal_bayar))
        self.__kembalian = Decimal(str(kembalian))
        self.__status = status
        self.__tanggal_bayar = tanggal_bayar or datetime.now()

    @property
    def id_pembayaran(self):
        return self.__id_pembayaran

    @property
    def id_transaksi(self):
        return self.__id_transaksi

    @property
    def total_tagihan(self):
        return self.__total_tagihan

    @property
    def nominal_bayar(self):
        return self.__nominal_bayar

    @property
    def kembalian(self):
        return self.__kembalian

    @property
    def status(self):
        return self.__status

    @property
    def tanggal_bayar(self):
        return self.__tanggal_bayar

    def get_info(self):
        return {
            "id_pembayaran": self.__id_pembayaran,
            "id_transaksi": self.__id_transaksi,
            "total_tagihan": self.__total_tagihan,
            "nominal_bayar": self.__nominal_bayar,
            "kembalian": self.__kembalian,
            "status": self.__status,
            "tanggal_bayar": self.__tanggal_bayar
        }
