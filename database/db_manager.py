import sqlite3
import os

# Menentukan lokasi file database di dalam folder yang sama dengan db_manager.py
DB_NAME = os.path.join(os.path.dirname(__file__), "kasir_cuci.db")

def buat_koneksi():
    """Membuat koneksi ke database SQLite."""
    conn = sqlite3.connect(DB_NAME)
    return conn

def inisialisasi_database():
    """Membuat tabel transaksi jika belum ada di database."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    
    # Membuat tabel transaksi dengan kolom kategori_kendaraan
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transaksi (
            id_transaksi TEXT PRIMARY KEY,
            nama_pelanggan TEXT NOT NULL,
            no_plat TEXT NOT NULL,
            jenis_kendaraan TEXT NOT NULL,
            jenis_layanan TEXT NOT NULL,
            total_harga REAL NOT NULL,
            jumlah_bayar REAL NOT NULL,
            kembalian REAL NOT NULL,
            tanggal_transaksi TEXT NOT NULL,
            kategori_kendaraan TEXT DEFAULT ''
        )
    """)
    
    # Migrasi otomatis: cek apakah kolom kategori_kendaraan sudah ada
    try:
        cursor.execute("SELECT kategori_kendaraan FROM transaksi LIMIT 1")
    except sqlite3.OperationalError:
        # Kolom belum ada, tambahkan kolom tersebut
        cursor.execute("ALTER TABLE transaksi ADD COLUMN kategori_kendaraan TEXT DEFAULT ''")
    
    conn.commit()
    conn.close()

def simpan_transaksi(trx_id, nama, plat, kendaraan, kategori, layanan, total, bayar, kembalian, tanggal):
    """Operasi CREATE: Menyimpan data transaksi baru ke SQLite."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO transaksi (id_transaksi, nama_pelanggan, no_plat, jenis_kendaraan, kategori_kendaraan, jenis_layanan, total_harga, jumlah_bayar, kembalian, tanggal_transaksi)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (trx_id, nama, plat, kendaraan, kategori, layanan, total, bayar, kembalian, tanggal))
        conn.commit()
        return True, "Data transaksi berhasil disimpan ke database."
    except sqlite3.IntegrityError:
        return False, "Gagal menyimpan: ID Transaksi sudah terdaftar."
    except Exception as e:
        return False, f"Terjadi kesalahan database: {e}"
    finally:
        conn.close()

def ambil_semua_transaksi():
    """Operasi READ: Mengambil seluruh riwayat data transaksi."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    cursor.execute("SELECT id_transaksi, nama_pelanggan, no_plat, jenis_kendaraan, jenis_layanan, total_harga, jumlah_bayar, kembalian, tanggal_transaksi, kategori_kendaraan FROM transaksi ORDER BY tanggal_transaksi DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows

def perbarui_transaksi(trx_id, nama, plat, kendaraan, kategori, layanan, total, bayar, kembalian):
    """Operasi UPDATE: Memperbarui data pelanggan atau nominal bayar berdasarkan ID."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE transaksi 
            SET nama_pelanggan = ?, no_plat = ?, jenis_kendaraan = ?, kategori_kendaraan = ?, jenis_layanan = ?, total_harga = ?, jumlah_bayar = ?, kembalian = ?
            WHERE id_transaksi = ?
        """, (nama, plat, kendaraan, kategori, layanan, total, bayar, kembalian, trx_id))
        conn.commit()
        return True, "Data transaksi berhasil diperbarui."
    except Exception as e:
        return False, f"Gagal memperbarui data: {e}"
    finally:
        conn.close()

def hapus_transaksi(trx_id):
    """Operasi DELETE: Menghapus data transaksi tertentu berdasarkan ID."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM transaksi WHERE id_transaksi = ?", (trx_id,))
        conn.commit()
        return True, "Data transaksi berhasil dihapus dari database."
    except Exception as e:
        return False, f"Gagal menghapus data: {e}"
    finally:
        conn.close()

# --- FUNGSI QUERY STATISTIK DAN REKAP ---

def ambil_transaksi_harian(tanggal_str):
    """Mengambil transaksi pada tanggal tertentu (format tanggal_str: 'YYYY-MM-DD')."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id_transaksi, nama_pelanggan, no_plat, jenis_kendaraan, jenis_layanan, total_harga, jumlah_bayar, kembalian, tanggal_transaksi, kategori_kendaraan 
        FROM transaksi 
        WHERE strftime('%Y-%m-%d', tanggal_transaksi) = ?
        ORDER BY tanggal_transaksi DESC
    """, (tanggal_str,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def ambil_transaksi_bulanan(bulan_str):
    """Mengambil transaksi pada bulan tertentu (format bulan_str: 'YYYY-MM')."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id_transaksi, nama_pelanggan, no_plat, jenis_kendaraan, jenis_layanan, total_harga, jumlah_bayar, kembalian, tanggal_transaksi, kategori_kendaraan 
        FROM transaksi 
        WHERE strftime('%Y-%m', tanggal_transaksi) = ?
        ORDER BY tanggal_transaksi DESC
    """, (bulan_str,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def ambil_transaksi_tahunan(tahun_str):
    """Mengambil transaksi pada tahun tertentu (format tahun_str: 'YYYY')."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id_transaksi, nama_pelanggan, no_plat, jenis_kendaraan, jenis_layanan, total_harga, jumlah_bayar, kembalian, tanggal_transaksi, kategori_kendaraan 
        FROM transaksi 
        WHERE strftime('%Y', tanggal_transaksi) = ?
        ORDER BY tanggal_transaksi DESC
    """, (tahun_str,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def ambil_semua_tanggal_unik():
    """Mengambil semua tanggal unik yang terdaftar di database untuk filter (format: YYYY-MM-DD)."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT strftime('%Y-%m-%d', tanggal_transaksi) as tgl FROM transaksi ORDER BY tgl DESC")
    rows = [r[0] for r in cursor.fetchall() if r[0] is not None]
    conn.close()
    return rows

def ambil_semua_bulan_unik():
    """Mengambil semua bulan unik yang terdaftar di database untuk filter (format: YYYY-MM)."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT strftime('%Y-%m', tanggal_transaksi) as bln FROM transaksi ORDER BY bln DESC")
    rows = [r[0] for r in cursor.fetchall() if r[0] is not None]
    conn.close()
    return rows

def ambil_semua_tahun_unik():
    """Mengambil semua tahun unik yang terdaftar di database untuk filter (format: YYYY)."""
    conn = buat_koneksi()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT strftime('%Y', tanggal_transaksi) as thn FROM transaksi ORDER BY thn DESC")
    rows = [r[0] for r in cursor.fetchall() if r[0] is not None]
    conn.close()
    return rows

# Inisialisasi otomatis saat db_manager dimuat pertama kali
inisialisasi_database()