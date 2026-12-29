
class Sparepart:
    def __init__(self, id_sparepart, id_supplier, nama, harga, stok):
        self.__id_sparepart = id_sparepart
        self.__id_supplier = id_supplier
        self.__nama = nama
        self.harga = harga
        self.stok = stok

    @property
    def id_sparepart(self):
        return self.__id_sparepart

    @property
    def id_supplier(self):
        return self.__id_supplier

    @property
    def nama(self):
        return self.__nama

    @property
    def harga(self):
        return self.__harga

    @harga.setter
    def harga(self, nilai):
        if nilai < 0:
            raise ValueError("Harga tidak boleh negatif")
        self.__harga = nilai

    @property
    def stok(self):
        return self.__stok

    @stok.setter
    def stok(self, nilai):
        if nilai < 0:
            raise ValueError("Stok tidak boleh negatif")
        self.__stok = nilai

    def kurangi_stok(self, jumlah):
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari nol")

        if jumlah > self.__stok:
            raise ValueError("Stok tidak mencukupi")

        self.__stok -= jumlah

    def tambah_stok(self, jumlah):
        if jumlah <= 0:
            raise ValueError("Jumlah harus lebih dari nol")

        self.__stok += jumlah

    def get_info(self):
        return {
            "id_sparepart": self.__id_sparepart,
            "id_supplier": self.__id_supplier,
            "nama": self.__nama,
            "harga": self.__harga,
            "stok": self.__stok
        }
