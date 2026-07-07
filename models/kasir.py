class Kasir:
    def __init__(self, nama_kasir):
        self._nama_kasir = nama_kasir
        self._total_pendapatan = 0.0
        self._jumlah_transaksi_selesai = 0

    def buat_transaksi(self, nama_pelanggan, kendaraan, layanan, jumlah_bayar):
        from models.transaksi import Transaksi
        return Transaksi(nama_pelanggan, kendaraan, layanan, jumlah_bayar, kasir=self)

    def proses_pembayaran(self, t):
        valid, msg = t.validasi()
        if not valid:
            return False
        self._total_pendapatan += t.total_harga
        self._jumlah_transaksi_selesai += 1
        return True

    def cetak_struk(self, t):
        from utils.pdf_generator import PDFGenerator
        generator = PDFGenerator()
        generator.generate_pdf(t, f"struk_{t.id_transaksi}.pdf")

    def get_transaksi_by_status(self, status):
        return []

    def get_nama_kasir(self):
        return self._nama_kasir

    def get_total_pendapatan(self):
        return self._total_pendapatan
