from abc import ABC, abstractmethod

class LayananCuci(ABC):
    def __init__(self, kode_layanan, nama_layanan):
        self.kode_layanan = kode_layanan
        self.nama_layanan = nama_layanan

    @abstractmethod
    def hitung_harga(self, kendaraan):
        """Metode abstrak untuk menghitung harga berdasarkan objek kendaraan."""
        pass

# =============================================================
# TABEL HARGA:
#   Motor                  : 15.000
#   Mobil - Sedan          : 35.000
#   Mobil - MPV            : 45.000
#   Mobil - SUV            : 55.000
#   Mobil - Sport Car      : 75.000
# =============================================================
class CuciStandar(LayananCuci):
    def __init__(self):
        super().__init__("LYN01", "Cuci Standar")

    def hitung_harga(self, kendaraan):
        if kendaraan.jenis == "Motor":
            return 15_000
        tipe = getattr(kendaraan, "tipe_mobil", "Sedan")
        harga_map = {"Sedan": 35_000, "MPV": 45_000, "SUV": 55_000, "Sport Car": 75_000}
        return harga_map.get(tipe, 35_000)

# =============================================================
# TABEL HARGA:
#   Motor                  : 25.000
#   Mobil - Sedan          : 60.000
#   Mobil - MPV            : 75.000
#   Mobil - SUV            : 90.000
#   Mobil - Sport Car      : 120.000
# =============================================================
class CuciExpress(LayananCuci):
    def __init__(self):
        super().__init__("LYN02", "Cuci Express")

    def hitung_harga(self, kendaraan):
        if kendaraan.jenis == "Motor":
            return 25_000
        tipe = getattr(kendaraan, "tipe_mobil", "Sedan")
        harga_map = {"Sedan": 60_000, "MPV": 75_000, "SUV": 90_000, "Sport Car": 120_000}
        return harga_map.get(tipe, 60_000)

# =============================================================
# TABEL HARGA:
#   Motor                  : 50.000
#   Mobil - Sedan          : 125.000
#   Mobil - MPV            : 150.000
#   Mobil - SUV            : 185.000
#   Mobil - Sport Car      : 250.000
# =============================================================
class CuciSalon(LayananCuci):
    def __init__(self):
        super().__init__("LYN03", "Cuci Salon")

    def hitung_harga(self, kendaraan):
        if kendaraan.jenis == "Motor":
            return 50_000
        tipe = getattr(kendaraan, "tipe_mobil", "Sedan")
        harga_map = {"Sedan": 125_000, "MPV": 150_000, "SUV": 185_000, "Sport Car": 250_000}
        return harga_map.get(tipe, 125_000)