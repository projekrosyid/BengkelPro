
class Supplier:
    def __init__(self, id_supplier, nama, alamat, telepon):
        self.__id_supplier = id_supplier
        self.__nama = nama
        self.__alamat = alamat
        self.__telepon = telepon

    @property
    def id_supplier(self):
        return self.__id_supplier

    @property
    def nama(self):
        return self.__nama

    @property
    def alamat(self):
        return self.__alamat

    @property
    def telepon(self):
        return self.__telepon

    def get_info(self):
        return {
            "id_supplier": self.__id_supplier,
            "nama": self.__nama,
            "alamat": self.__alamat,
            "telepon": self.__telepon
        }
