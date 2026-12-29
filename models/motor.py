
class Motor:
    def __init__(self, id_motor, id_pelanggan, nomor_polisi,
                 merek, tipe, tahun, kapasitas_cc, transmisi,
                 pelanggan=None):

        if pelanggan is not None and pelanggan.id_pelanggan != id_pelanggan:
            raise ValueError(
                "ID pelanggan dan objek pelanggan tidak konsisten."
            )

        self.__id_motor = id_motor
        self.__id_pelanggan = id_pelanggan
        self.__nomor_polisi = nomor_polisi
        self.__merek = merek
        self.__tipe = tipe
        self.__tahun = tahun
        self.__kapasitas_cc = kapasitas_cc
        self.__transmisi = transmisi
        self.__pelanggan = pelanggan

        if self.__pelanggan is not None:
            self.__pelanggan.tambah_motor(self)

    @property
    def id_motor(self):
        return self.__id_motor

    @property
    def id_pelanggan(self):
        return self.__id_pelanggan

    @property
    def nomor_polisi(self):
        return self.__nomor_polisi

    @property
    def merek(self):
        return self.__merek

    @property
    def pelanggan(self):
        return self.__pelanggan

    def get_info(self):
        return {
            "id_motor": self.__id_motor,
            "id_pelanggan": self.__id_pelanggan,
            "nomor_polisi": self.__nomor_polisi,
            "merek": self.__merek,
            "tipe": self.__tipe,
            "tahun": self.__tahun,
            "kapasitas_cc": self.__kapasitas_cc,
            "transmisi": self.__transmisi,
            "pelanggan": (
                {
                    "id_pelanggan": self.__pelanggan.id_pelanggan,
                    "nama": self.__pelanggan.nama,
                    "alamat": self.__pelanggan.alamat,
                    "telepon": self.__pelanggan.telepon,
                }
                if self.__pelanggan is not None
                else None
            )
        }
