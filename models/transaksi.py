import datetime

class Transaksi:
    def __init__(self, nama_pelanggan, kendaraan, layanan, jumlah_bayar, kasir=None):
        self.nama_pelanggan = nama_pelanggan
        self.kendaraan = kendaraan  # Objek dari class Kendaraan
        self.layanan = layanan      # Objek dari class LayananCuci
        self.jumlah_bayar = jumlah_bayar
        self.kasir = kasir          # Objek dari class Kasir
        
        # Kalkulasi otomatis
        self.total_harga = self.layanan.hitung_harga(self.kendaraan)
        self.kembalian = self.jumlah_bayar - self.total_harga
        self.tanggal = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.id_transaksi = f"TRX-{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}"

    def validasi(self):
        """Menerapkan materi Validasi Input pada tingkat model."""
        if not self.nama_pelanggan.strip():
            return False, "Nama pelanggan tidak boleh kosong."
        if not self.kendaraan.no_plat.strip():
            return False, "Nomor plat kendaraan tidak boleh kosong."
        if self.jumlah_bayar < self.total_harga:
            return False, f"Pembayaran kurang! Total harga adalah Rp {self.total_harga:,}."
        return True, "Validasi berhasil."