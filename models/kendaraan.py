class Kendaraan:
    def __init__(self, no_plat, jenis, pemilik="", warna=""):
        self.no_plat = no_plat
        self.jenis = jenis  # 'Motor' atau 'Mobil'
        self.pemilik = pemilik
        self.warna = warna

    def get_jenis_kendaraan(self):
        return self.jenis

    def get_nomor_polisi(self):
        return self.no_plat

    def get_pemilik(self):
        return self.pemilik

    def get_warna(self):
        return self.warna

    def get_info_kendaraan(self):
        return f"{self.jenis} - Plat: {self.no_plat}, Pemilik: {self.pemilik}, Warna: {self.warna}"

class Motor(Kendaraan):
    def __init__(self, no_plat, pemilik="", warna="", tipe_motor=""):
        super().__init__(no_plat, "Motor", pemilik, warna)
        self.tipe_motor = tipe_motor

    def get_tipe_motor(self):
        return self.tipe_motor

    def get_info_kendaraan(self):
        return f"Motor ({self.tipe_motor}) - Plat: {self.no_plat}, Pemilik: {self.pemilik}, Warna: {self.warna}"

class Mobil(Kendaraan):
    def __init__(self, no_plat, pemilik="", warna="", tipe_mobil="", double_cabin=False):
        super().__init__(no_plat, "Mobil", pemilik, warna)
        self.tipe_mobil = tipe_mobil  # SUV, MPV, Sport Car, Sedan
        self.double_cabin = double_cabin

    def get_tipe_mobil(self):
        return self.tipe_mobil

    def is_double_cabin(self):
        return self.double_cabin

    def get_info_kendaraan(self):
        cabin_info = " (Double Cabin)" if self.double_cabin else ""
        return f"Mobil ({self.tipe_mobil}{cabin_info}) - Plat: {self.no_plat}, Pemilik: {self.pemilik}, Warna: {self.warna}"