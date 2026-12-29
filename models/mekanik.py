
class Mekanik:
    def __init__(self, id_mekanik, nama, keahlian, status="Aktif"):
        self.__id_mekanik = id_mekanik
        self.__nama = nama
        self.__keahlian = keahlian
        self.__status = status

    @property
    def id_mekanik(self):
        return self.__id_mekanik

    @property
    def nama(self):
        return self.__nama

    @property
    def keahlian(self):
        return self.__keahlian

    @property
    def status(self):
        return self.__status

    def periksa_motor(self):
        if self.__status != "Aktif":
            raise ValueError("Mekanik sedang tidak aktif")

        return f"Motor sedang diperiksa oleh {self.__nama}"

    def kerjakan_servis(self):
        if self.__status != "Aktif":
            raise ValueError("Mekanik sedang tidak aktif")

        return f"{self.__nama} mulai mengerjakan servis"

    def get_info(self):
        return {
            "id_mekanik": self.__id_mekanik,
            "nama": self.__nama,
            "keahlian": self.__keahlian,
            "status": self.__status
        }
