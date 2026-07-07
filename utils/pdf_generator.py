import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from utils.interface_cetak import ICetakStruk

class PDFGenerator(ICetakStruk):
    def generate_pdf(self, transaksi, file_path):
        # Siapkan dokumen dengan ukuran letter
        doc = SimpleDocTemplate(
            file_path, 
            pagesize=letter,
            rightMargin=30, 
            leftMargin=30, 
            topMargin=30, 
            bottomMargin=30
        )
        
        # Ambil template gaya tulisan bawaan
        styles = getSampleStyleSheet()
        
        # Buat gaya tulisan khusus struk (menggunakan font Monospace agar teks sejajar)
        style_normal = ParagraphStyle(
            'StrukNormal',
            parent=styles['Normal'],
            fontName='Courier',
            fontSize=10,
            leading=12
        )
        
        style_center = ParagraphStyle(
            'StrukCenter',
            parent=style_normal,
            alignment=1 # 1 artinya Center
        )
        
        # Susun komponen isi struk (Story)
        story = []
        
        # Header Struk
        story.append(Paragraph("==================================================", style_center))
        story.append(Paragraph("<b>KASIR CUCI MOTOR & MOBIL</b>", style_center))
        story.append(Paragraph("Bersih Kilap Segar", style_center))
        story.append(Paragraph("==================================================", style_center))
        story.append(Spacer(1, 10))
        
        # Detail Transaksi
        story.append(Paragraph(f"No. Transaksi : {transaksi.id_transaksi}", style_normal))
        story.append(Paragraph(f"Tanggal       : {transaksi.tanggal}", style_normal))
        story.append(Paragraph(f"Pelanggan     : {transaksi.nama_pelanggan}", style_normal))
        
        # Tampilkan Kasir jika ada
        nama_kasir = "Kasir Admin"
        if hasattr(transaksi, "kasir") and transaksi.kasir:
            nama_kasir = transaksi.kasir.get_nama_kasir()
        elif hasattr(transaksi, "nama_kasir") and transaksi.nama_kasir: # fallback if loaded from db
            nama_kasir = transaksi.nama_kasir
        story.append(Paragraph(f"Kasir         : {nama_kasir}", style_normal))
        story.append(Spacer(1, 10))
        
        # Detail Kendaraan
        story.append(Paragraph("------------------ DATA KENDARAAN ------------------", style_center))
        jenis_k = transaksi.kendaraan.jenis
        if jenis_k == "Mobil" and hasattr(transaksi.kendaraan, "tipe_mobil") and transaksi.kendaraan.tipe_mobil:
            jenis_k = f"Mobil ({transaksi.kendaraan.tipe_mobil})"
        elif jenis_k == "Motor" and hasattr(transaksi.kendaraan, "tipe_motor") and transaksi.kendaraan.tipe_motor:
            jenis_k = f"Motor ({transaksi.kendaraan.tipe_motor})"
            
        story.append(Paragraph(f"Jenis Kendaraan : {jenis_k}", style_normal))
        story.append(Paragraph(f"No. Polisi      : {transaksi.kendaraan.no_plat}", style_normal))
        story.append(Spacer(1, 10))
        
        # Detail Layanan dan Pembayaran
        story.append(Paragraph("-------------------- DETAIL BIAYA --------------------", style_center))
        story.append(Paragraph(f"Layanan Pilihan : {transaksi.layanan.nama_layanan}", style_normal))
        story.append(Paragraph(f"Total Tarif     : Rp {int(transaksi.total_harga):,}", style_normal))
        story.append(Paragraph(f"Jumlah Bayar    : Rp {int(transaksi.jumlah_bayar):,}", style_normal))
        story.append(Paragraph(f"Kembalian       : Rp {int(transaksi.kembalian):,}", style_normal))
        story.append(Spacer(1, 10))
        
        story.append(Paragraph("==================================================", style_center))
        story.append(Paragraph("<b>STATUS : SELESAI</b>", style_center))
        story.append(Paragraph("==================================================", style_center))
        
        # Bangun file PDF fisik
        doc.build(story)