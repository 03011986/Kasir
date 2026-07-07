from abc import ABC, abstractmethod

class ICetakStruk(ABC):
    @abstractmethod
    def generate_pdf(self, transaksi, file_path):
        """Metode wajib untuk menghasilkan dokumen cetak berformat PDF."""
        pass