
class LayananServis:
    def __init__(self, id_layanan, nama, jenis, biaya_dasar, deskripsi=""):
        if biaya_dasar < 0:
            raise ValueError("Biaya tidak boleh negatif")

        self.__id_layanan = id_layanan
        self.__nama = nama
        self.__jenis = jenis
        self.__biaya_dasar = biaya_dasar
        self.__deskripsi = deskripsi

    @property
    def id_layanan(self):
        return self.__id_layanan

    @property
    def nama(self):
        return self.__nama

    @property
    def jenis(self):
        return self.__jenis

    @property
    def biaya_dasar(self):
        return self.__biaya_dasar

    @property
    def deskripsi(self):
        return self.__deskripsi

    def hitung_biaya(self):
        raise NotImplementedError(
            "Metode ini harus diimplementasikan oleh class turunan"
        )

    def get_info(self):
        return {
            "id_layanan": self.__id_layanan,
            "nama": self.__nama,
            "jenis": self.__jenis,
            "biaya_dasar": self.__biaya_dasar,
            "biaya": self.hitung_biaya(),
            "deskripsi": self.__deskripsi
        }


class ServisRingan(LayananServis):
    def hitung_biaya(self):
        return self.biaya_dasar


class TuneUp(LayananServis):
    def hitung_biaya(self):
        return self.biaya_dasar + 25000


class ServisBesar(LayananServis):
    def hitung_biaya(self):
        return self.biaya_dasar + 75000


class PemeriksaanSaja(LayananServis):
    def hitung_biaya(self):
        return self.biaya_dasar
