
class Pelanggan:
    def __init__(self, id_pelanggan, nama, alamat, telepon):
        self.__id_pelanggan = id_pelanggan
        self.__nama = nama
        self.__alamat = alamat
        self.__telepon = telepon
        self.__motor = []

    # Getter
    @property
    def id_pelanggan(self):
        return self.__id_pelanggan

    @property
    def nama(self):
        return self.__nama

    @property
    def alamat(self):
        return self.__alamat

    @property
    def telepon(self):
        return self.__telepon

    @property
    def motor(self):
        return tuple(self.__motor)

    def tambah_motor(self, motor):
        if motor not in self.__motor:
            self.__motor.append(motor)

    # Setter dengan validasi
    @nama.setter
    def nama(self, nilai):
        if not nilai.strip():
            raise ValueError("Nama tidak boleh kosong")
        self.__nama = nilai

    @telepon.setter
    def telepon(self, nilai):
        if not nilai.strip():
            raise ValueError("Nomor telepon tidak boleh kosong")
        self.__telepon = nilai

    def get_info(self):
        return {
            "id_pelanggan": self.__id_pelanggan,
            "nama": self.__nama,
            "alamat": self.__alamat,
            "telepon": self.__telepon,
            "motor": [
                {
                    "id_motor": item.id_motor,
                    "nomor_polisi": item.nomor_polisi,
                    "merek": item.merek,
                }
                for item in self.__motor
            ]
        }
