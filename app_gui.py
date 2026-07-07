import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import datetime

from models.kendaraan import Motor, Mobil
from models.layanan import CuciStandar, CuciExpress, CuciSalon
from models.transaksi import Transaksi
from models.kasir import Kasir
from database.db_manager import (
    simpan_transaksi,
    ambil_semua_transaksi,
    hapus_transaksi,
    inisialisasi_database,
)
from utils.pdf_generator import PDFGenerator


# ═══════════════════════════════════════════════════════════════
#  TABEL HARGA REFERENSI (ditampilkan di info panel)
# ═══════════════════════════════════════════════════════════════
PRICE_TABLE = {
    "Cuci Standar":  {"Motor": 15_000,  "Sedan": 35_000,  "MPV": 45_000,  "SUV": 55_000,  "Sport Car": 75_000},
    "Cuci Express":  {"Motor": 25_000,  "Sedan": 60_000,  "MPV": 75_000,  "SUV": 90_000,  "Sport Car": 120_000},
    "Cuci Salon":    {"Motor": 50_000,  "Sedan": 125_000, "MPV": 150_000, "SUV": 185_000, "Sport Car": 250_000},
}


class KasirApp(tk.Tk):
    # ── Warna Tema Monochrome (Hitam, Putih, Abu-abu) ────────
    C_BG          = "#F5F5F5"   # Abu-abu sangat terang (background)
    C_SURFACE     = "#FFFFFF"   # Putih bersih (card/panel)
    C_SURFACE2    = "#EBEBEB"   # Abu-abu muda (panel sekunder)
    C_BORDER      = "#D0D0D0"   # Garis batas abu-abu
    C_GOLD        = "#1A1A1A"   # Hitam pekat (aksen utama)
    C_GOLD_LIGHT  = "#444444"   # Abu-abu gelap (hover/accent)
    C_GOLD_DARK   = "#888888"   # Abu-abu medium (shadow)
    C_EMERALD     = "#1A1A1A"   # Hitam (sukses)
    C_RUBY        = "#333333"   # Abu-abu sangat gelap (hapus)
    C_SLATE       = "#888888"   # Abu-abu (teks muted)
    C_TEXT        = "#1A1A1A"   # Hitam (teks utama)
    C_TEXT2       = "#666666"   # Abu-abu gelap (teks sekunder)
    C_HEADER_TXT  = "#1A1A1A"   # Hitam (teks heading)

    def __init__(self):
        super().__init__()
        self.title("UAS PBO — Kasir Cuci Kendaraan")
        self.geometry("1200x720")
        self.minsize(1100, 640)
        self.configure(bg=self.C_BG)
        self.resizable(True, True)

        inisialisasi_database()

        # Kasir sesi sederhana (tanpa login)
        self.kasir = Kasir("Admin")

        # ── Variabel Form ────────────────────────────────────
        self.var_nama       = tk.StringVar()
        self.var_plat       = tk.StringVar()
        self.var_kendaraan  = tk.StringVar()
        self.var_kategori   = tk.StringVar(value="Sedan")
        self.var_layanan    = tk.StringVar()
        self.var_total      = tk.DoubleVar(value=0.0)
        self.var_bayar      = tk.StringVar()

        self.var_kendaraan.trace_add("write", self._on_kendaraan_change)
        self.var_kategori.trace_add("write",  self.update_tarif)
        self.var_layanan.trace_add("write",   self.update_tarif)
        self.var_bayar.trace_add("write",     self.update_kembalian)

        self._apply_style()
        self._build_ui()
        self.load_data()

    # ──────────────────────────────────────────────────────────
    # STYLE
    # ──────────────────────────────────────────────────────────
    def _apply_style(self):
        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        self.style.configure(".",
            background=self.C_SURFACE,
            foreground=self.C_TEXT,
            font=("Segoe UI", 10),
            fieldbackground=self.C_SURFACE2,
            selectbackground=self.C_GOLD_DARK,
            selectforeground=self.C_TEXT,
            bordercolor=self.C_BORDER,
            troughcolor=self.C_BG,
            arrowcolor=self.C_TEXT,
        )

        # Treeview
        self.style.configure("Luxury.Treeview",
            background=self.C_SURFACE,
            foreground=self.C_TEXT,
            fieldbackground=self.C_SURFACE,
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        self.style.configure("Luxury.Treeview.Heading",
            background=self.C_SURFACE2,
            foreground=self.C_TEXT,
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            padding=8,
        )
        self.style.map("Luxury.Treeview",
            background=[("selected", self.C_GOLD_DARK)],
            foreground=[("selected", self.C_SURFACE)],
        )

        # Scrollbar
        self.style.configure("Luxury.Vertical.TScrollbar",
            gripcount=0,
            background=self.C_BORDER,
            troughcolor=self.C_SURFACE,
            arrowcolor=self.C_TEXT,
            borderwidth=0,
        )

        # Combobox
        self.style.configure("Luxury.TCombobox",
            fieldbackground=self.C_SURFACE2,
            background=self.C_SURFACE2,
            foreground=self.C_TEXT,
            arrowcolor=self.C_TEXT,
            bordercolor=self.C_BORDER,
            lightcolor=self.C_BORDER,
            darkcolor=self.C_BORDER,
            padding=6,
        )
        self.style.map("Luxury.TCombobox",
            fieldbackground=[("readonly", self.C_SURFACE2)],
            foreground=[("readonly", self.C_TEXT)],
        )

        # Entry
        self.style.configure("Luxury.TEntry",
            fieldbackground=self.C_SURFACE2,
            foreground=self.C_TEXT,
            bordercolor=self.C_BORDER,
            lightcolor=self.C_BORDER,
            darkcolor=self.C_BORDER,
            padding=6,
        )

        # Notebook (tab rekap)
        self.style.configure("Luxury.TNotebook",
            background=self.C_BG,
            borderwidth=0,
        )
        self.style.configure("Luxury.TNotebook.Tab",
            background=self.C_SURFACE2,
            foreground=self.C_TEXT2,
            padding=[16, 8],
            font=("Segoe UI", 9, "bold"),
        )
        self.style.map("Luxury.TNotebook.Tab",
            background=[("selected", self.C_SURFACE)],
            foreground=[("selected", self.C_TEXT)],
        )

    # ──────────────────────────────────────────────────────────
    # UI BUILD
    # ──────────────────────────────────────────────────────────
    def _build_ui(self):
        self._build_header()

        # Root container
        root_frame = tk.Frame(self, bg=self.C_BG)
        root_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        root_frame.columnconfigure(0, weight=5, minsize=380)
        root_frame.columnconfigure(1, weight=8)
        root_frame.rowconfigure(0, weight=1)

        self._build_left_panel(root_frame)
        self._build_right_panel(root_frame)

    # ── Header ───────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self, bg=self.C_SURFACE, height=80)
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        # Left: Brand
        brand_frame = tk.Frame(hdr, bg=self.C_SURFACE)
        brand_frame.pack(side="left", padx=28, pady=10)

        tk.Label(brand_frame, text="KASIR CUCI KENDARAAN",
                 fg=self.C_TEXT, bg=self.C_SURFACE,
                 font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(brand_frame, text="Sistem Informasi Kasir — UAS PBO",
                 fg=self.C_TEXT2, bg=self.C_SURFACE,
                 font=("Segoe UI", 9)).pack(anchor="w")

        # Right: date-time live label
        right_frame = tk.Frame(hdr, bg=self.C_SURFACE)
        right_frame.pack(side="right", padx=28)

        self.lbl_clock = tk.Label(right_frame, text="",
                                  fg=self.C_TEXT, bg=self.C_SURFACE,
                                  font=("Segoe UI", 11, "bold"))
        self.lbl_clock.pack(anchor="e")
        tk.Label(right_frame, text="Jakarta, Indonesia",
                 fg=self.C_TEXT2, bg=self.C_SURFACE,
                 font=("Segoe UI", 8)).pack(anchor="e")

        # Thin divider under header
        tk.Frame(self, bg=self.C_BORDER, height=1).pack(fill="x")

        self._tick_clock()

    def _tick_clock(self):
        now = datetime.datetime.now().strftime("%A, %d %B %Y   %H:%M:%S")
        self.lbl_clock.config(text=now)
        self.after(1000, self._tick_clock)

    # ── Left Panel: Form ─────────────────────────────────────
    def _build_left_panel(self, parent):
        left = tk.Frame(parent, bg=self.C_BG)
        left.grid(row=0, column=0, padx=(0, 12), sticky="nsew")
        left.columnconfigure(0, weight=1)
        left.rowconfigure(0, weight=1)
        left.rowconfigure(1, weight=0)

        # ── Card Form ──
        card = tk.Frame(left, bg=self.C_SURFACE,
                        highlightbackground=self.C_BORDER, highlightthickness=1)
        card.grid(row=0, column=0, sticky="nsew")

        inner = tk.Frame(card, bg=self.C_SURFACE)
        inner.pack(fill="both", expand=True, padx=24, pady=22)
        inner.columnconfigure(1, weight=1)

        # Title with accent bar
        title_row = tk.Frame(inner, bg=self.C_SURFACE)
        title_row.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 18))

        tk.Frame(title_row, bg=self.C_TEXT, width=4).pack(side="left", fill="y", padx=(0, 10))
        tk.Label(title_row, text="TRANSAKSI BARU",
                 fg=self.C_TEXT, bg=self.C_SURFACE,
                 font=("Segoe UI", 11, "bold")).pack(side="left", anchor="w")

        # ── Form Fields ──
        fields = [
            ("Nama Pelanggan",    1, "nama"),
            ("Jenis Kendaraan",   2, "kendaraan"),
            ("Kategori Mobil",    3, "kategori"),
            ("Nomor Plat Polisi", 4, "plat"),
            ("Paket Layanan",     5, "layanan"),
        ]
        for label, row, _ in fields:
            self._gold_label(inner, label, row)

        # Nama
        ttk.Entry(inner, textvariable=self.var_nama,
                  style="Luxury.TEntry").grid(row=1, column=1, sticky="ew", pady=5)

        # Jenis Kendaraan
        self.cb_kendaraan = ttk.Combobox(inner, textvariable=self.var_kendaraan,
                                         values=["Motor", "Mobil"],
                                         state="readonly", style="Luxury.TCombobox")
        self.cb_kendaraan.grid(row=2, column=1, sticky="ew", pady=5)

        # Kategori Mobil (shown/hidden dynamically)
        self.lbl_kat = self._gold_label_ref(inner, "Kategori Mobil")
        self.cb_kategori = ttk.Combobox(inner, textvariable=self.var_kategori,
                                        values=["Sedan", "MPV", "SUV", "Sport Car"],
                                        state="readonly", style="Luxury.TCombobox")

        # Plat
        ttk.Entry(inner, textvariable=self.var_plat,
                  style="Luxury.TEntry").grid(row=4, column=1, sticky="ew", pady=5)

        # Layanan
        self.cb_layanan = ttk.Combobox(inner, textvariable=self.var_layanan,
                                       values=["Cuci Standar", "Cuci Express", "Cuci Salon"],
                                       state="readonly", style="Luxury.TCombobox")
        self.cb_layanan.grid(row=5, column=1, sticky="ew", pady=5)

        # ── Tarif Display ──
        self._gold_label(inner, "Total Tarif", 6)
        tarif_card = tk.Frame(inner, bg=self.C_SURFACE2,
                              highlightbackground=self.C_BORDER, highlightthickness=1)
        tarif_card.grid(row=6, column=1, sticky="w", pady=5)
        self.lbl_total = tk.Label(tarif_card, text="Rp 0",
                                  fg=self.C_TEXT, bg=self.C_SURFACE2,
                                  font=("Segoe UI", 15, "bold"), padx=14, pady=6)
        self.lbl_total.pack()

        # ── Bayar & Kembalian ──
        self._gold_label(inner, "Jumlah Bayar (Rp)", 7)
        ttk.Entry(inner, textvariable=self.var_bayar,
                  style="Luxury.TEntry").grid(row=7, column=1, sticky="ew", pady=5)

        self._gold_label(inner, "Kembalian", 8)
        self.badge_kembalian = tk.Frame(inner, bg=self.C_SURFACE2,
                                        highlightbackground=self.C_BORDER, highlightthickness=1)
        self.badge_kembalian.grid(row=8, column=1, sticky="w", pady=5)
        self.lbl_kembalian = tk.Label(self.badge_kembalian, text="Rp 0",
                                      fg=self.C_TEXT2, bg=self.C_SURFACE2,
                                      font=("Segoe UI", 11, "bold"), padx=14, pady=5)
        self.lbl_kembalian.pack()

        # ── Buttons ──
        btn_row = tk.Frame(inner, bg=self.C_SURFACE)
        btn_row.grid(row=9, column=0, columnspan=2, pady=(20, 0), sticky="ew")
        btn_row.columnconfigure(0, weight=1)
        btn_row.columnconfigure(1, weight=1)

        self._gold_button(btn_row, "✦  Simpan Transaksi",
                          self.C_SURFACE, self.C_TEXT, self.C_GOLD_LIGHT,
                          self.aksi_simpan).grid(row=0, column=0, padx=(0, 6), sticky="ew")

        self._flat_button(btn_row, "↺  Reset Form",
                          self.C_SURFACE2, self.C_TEXT2, self.C_BORDER,
                          self.reset_form).grid(row=0, column=1, padx=(6, 0), sticky="ew")

        # ── Price Reference Panel ──
        self._build_price_panel(left)

    def _build_price_panel(self, parent):
        """Mini price table untuk referensi kasir."""
        pcard = tk.Frame(parent, bg=self.C_SURFACE,
                         highlightbackground=self.C_BORDER, highlightthickness=1)
        pcard.grid(row=1, column=0, sticky="ew", pady=(10, 0))

        pinner = tk.Frame(pcard, bg=self.C_SURFACE)
        pinner.pack(fill="both", expand=True, padx=20, pady=14)

        title_row = tk.Frame(pinner, bg=self.C_SURFACE)
        title_row.pack(fill="x", pady=(0, 10))
        tk.Frame(title_row, bg=self.C_TEXT, width=4).pack(side="left", fill="y", padx=(0, 10))
        tk.Label(title_row, text="REFERENSI HARGA",
                 fg=self.C_TEXT, bg=self.C_SURFACE,
                 font=("Segoe UI", 9, "bold")).pack(side="left")

        headers = ["", "Standar", "Express", "Salon"]
        rows_data = [
            ("🏍 Motor",     "15rb",  "25rb",  "50rb"),
            ("🚗 Sedan",     "35rb",  "60rb",  "125rb"),
            ("🚐 MPV",       "45rb",  "75rb",  "150rb"),
            ("🚙 SUV",       "55rb",  "90rb",  "185rb"),
            ("🏎 Sport",     "75rb",  "120rb", "250rb"),
        ]

        grid = tk.Frame(pinner, bg=self.C_SURFACE)
        grid.pack(fill="x")

        for col, h in enumerate(headers):
            tk.Label(grid, text=h,
                     fg=self.C_TEXT if h else self.C_TEXT2,
                     bg=self.C_SURFACE2 if h else self.C_SURFACE,
                     font=("Segoe UI", 8, "bold"),
                     width=9, pady=4).grid(row=0, column=col, padx=1, pady=1, sticky="ew")

        for r, row_d in enumerate(rows_data):
            for c, cell in enumerate(row_d):
                bg = self.C_SURFACE if c == 0 else self.C_BG
                fg = self.C_TEXT if c == 0 else self.C_GOLD_LIGHT
                tk.Label(grid, text=cell, fg=fg, bg=bg,
                         font=("Segoe UI", 8),
                         width=9, pady=3).grid(row=r+1, column=c, padx=1, pady=1, sticky="ew")

    # ── Right Panel: Stats + Table ───────────────────────────
    def _build_right_panel(self, parent):
        right = tk.Frame(parent, bg=self.C_BG)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(1, weight=1)

        # ── Stats Row ──
        stats_row = tk.Frame(right, bg=self.C_BG)
        stats_row.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        for i in range(4):
            stats_row.columnconfigure(i, weight=1)

        self.lbl_stat_count  = self._stat_card(stats_row, 0, "📋", "TOTAL TRANSAKSI", "0", self.C_TEXT)
        self.lbl_stat_income = self._stat_card(stats_row, 1, "💰", "TOTAL PENDAPATAN", "Rp 0", self.C_TEXT)
        self.lbl_stat_motor  = self._stat_card(stats_row, 2, "🏍", "MOTOR",  "0 trx", self.C_SLATE)
        self.lbl_stat_mobil  = self._stat_card(stats_row, 3, "🚗", "MOBIL",  "0 trx", self.C_SLATE)

        # ── Table Card ──
        tcard = tk.Frame(right, bg=self.C_SURFACE,
                         highlightbackground=self.C_BORDER, highlightthickness=1)
        tcard.grid(row=1, column=0, sticky="nsew")

        tinner = tk.Frame(tcard, bg=self.C_SURFACE)
        tinner.pack(fill="both", expand=True, padx=20, pady=18)
        tinner.columnconfigure(0, weight=1)
        tinner.rowconfigure(1, weight=1)

        # Table title
        title_row = tk.Frame(tinner, bg=self.C_SURFACE)
        title_row.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        tk.Frame(title_row, bg=self.C_TEXT, width=4).pack(side="left", fill="y", padx=(0, 10))
        tk.Label(title_row, text="RIWAYAT TRANSAKSI",
                 fg=self.C_TEXT, bg=self.C_SURFACE,
                 font=("Segoe UI", 11, "bold")).pack(side="left", anchor="w")

        # Treeview
        frame_tree = tk.Frame(tinner, bg=self.C_SURFACE)
        frame_tree.grid(row=1, column=0, sticky="nsew")
        frame_tree.columnconfigure(0, weight=1)
        frame_tree.rowconfigure(0, weight=1)

        cols = ("id", "tanggal", "nama", "plat", "kendaraan", "kategori", "layanan", "total", "bayar", "kembalian")
        self.tree = ttk.Treeview(frame_tree, columns=cols, show="headings",
                                 selectmode="browse", style="Luxury.Treeview")

        headings = {
            "id": ("ID Transaksi", 120, "center"),
            "tanggal": ("Tanggal", 135, "center"),
            "nama": ("Pelanggan", 100, "w"),
            "plat": ("No. Plat", 80, "center"),
            "kendaraan": ("Jenis", 70, "center"),
            "kategori": ("Kategori", 80, "center"),
            "layanan": ("Paket", 100, "center"),
            "total": ("Total", 90, "e"),
            "bayar": ("Bayar", 90, "e"),
            "kembalian": ("Kembalian", 90, "e"),
        }
        for col, (hdr, w, anchor) in headings.items():
            self.tree.heading(col, text=hdr)
            self.tree.column(col, width=w, anchor=anchor)

        # Alternating row tags
        self.tree.tag_configure("odd",  background=self.C_SURFACE)
        self.tree.tag_configure("even", background=self.C_SURFACE2)

        sb = ttk.Scrollbar(frame_tree, orient="vertical", command=self.tree.yview,
                           style="Luxury.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<<TreeviewSelect>>", self.on_select_row)

        # Buttons row
        btn_row = tk.Frame(tinner, bg=self.C_SURFACE)
        btn_row.grid(row=2, column=0, pady=(14, 0), sticky="ew")

        self.btn_cetak = self._gold_button(btn_row, "👁  Lihat Struk",
                                           self.C_SURFACE, self.C_TEXT, self.C_GOLD_LIGHT,
                                           self.aksi_cetak)
        self.btn_cetak.config(state="disabled")
        self.btn_cetak.pack(side="left", padx=(0, 8))

        self.btn_hapus = self._flat_button(btn_row, "🗑  Hapus",
                                           self.C_SURFACE2, self.C_TEXT, self.C_BORDER,
                                           self.aksi_hapus)
        self.btn_hapus.config(state="disabled")
        self.btn_hapus.pack(side="left")

        self._flat_button(btn_row, "↺  Refresh",
                          self.C_SURFACE2, self.C_TEXT2, self.C_BORDER,
                          self.load_data).pack(side="right")

    # ──────────────────────────────────────────────────────────
    # WIDGET HELPERS
    # ──────────────────────────────────────────────────────────
    def _gold_label(self, parent, text, row):
        tk.Label(parent, text=text,
                 fg=self.C_TEXT2, bg=self.C_SURFACE,
                 font=("Segoe UI", 8, "bold")).grid(
                     row=row, column=0, sticky="w", pady=5, padx=(0, 14))

    def _gold_label_ref(self, parent, text):
        """Returns reference to a label without gridding it."""
        return tk.Label(parent, text=text,
                        fg=self.C_TEXT2, bg=self.C_SURFACE,
                        font=("Segoe UI", 8, "bold"))

    def _stat_card(self, parent, col, icon, label, value, color):
        card = tk.Frame(parent, bg=self.C_SURFACE,
                        highlightbackground=self.C_BORDER, highlightthickness=1)
        card.grid(row=0, column=col, padx=(0 if col == 0 else 6, 0), sticky="nsew")

        # top color strip
        tk.Frame(card, bg=color, height=3).pack(fill="x")

        inner = tk.Frame(card, bg=self.C_SURFACE)
        inner.pack(fill="both", expand=True, padx=14, pady=10)

        top = tk.Frame(inner, bg=self.C_SURFACE)
        top.pack(fill="x")
        tk.Label(top, text=icon, fg=color, bg=self.C_SURFACE,
                 font=("Segoe UI", 18)).pack(side="left")
        tk.Label(top, text=label, fg=self.C_TEXT2, bg=self.C_SURFACE,
                 font=("Segoe UI", 7, "bold")).pack(side="right", anchor="s", pady=6)

        lbl_val = tk.Label(inner, text=value, fg=color, bg=self.C_SURFACE,
                           font=("Segoe UI", 15, "bold"))
        lbl_val.pack(anchor="w")
        return lbl_val

    def _gold_button(self, parent, text, fg, bg, active_bg, cmd):
        return tk.Button(parent, text=text,
                         fg=fg, bg=bg,
                         activeforeground=fg, activebackground=active_bg,
                         font=("Segoe UI", 9, "bold"),
                         relief="flat", bd=0, cursor="hand2",
                         padx=16, pady=8,
                         highlightbackground=self.C_BORDER, highlightthickness=1,
                         command=cmd)

    def _flat_button(self, parent, text, bg, fg, active_bg, cmd):
        return tk.Button(parent, text=text,
                         fg=fg, bg=bg,
                         activeforeground=fg, activebackground=active_bg,
                         font=("Segoe UI", 9, "bold"),
                         relief="flat", bd=0, cursor="hand2",
                         padx=16, pady=8,
                         command=cmd)

    # ──────────────────────────────────────────────────────────
    # LOGIKA FORM
    # ──────────────────────────────────────────────────────────
    def _on_kendaraan_change(self, *args):
        jenis = self.var_kendaraan.get()
        if jenis == "Mobil":
            self.lbl_kat.grid(row=3, column=0, sticky="w", pady=5, padx=(0, 14))
            self.cb_kategori.grid(row=3, column=1, sticky="ew", pady=5)
            if not self.var_kategori.get():
                self.var_kategori.set("Sedan")
        else:
            self.lbl_kat.grid_remove()
            self.cb_kategori.grid_remove()
            self.var_kategori.set("")
        self.update_tarif()

    def update_tarif(self, *args):
        jenis_k   = self.var_kendaraan.get()
        layanan_n = self.var_layanan.get()

        if not jenis_k or not layanan_n:
            self.var_total.set(0.0)
            self.lbl_total.config(text="Rp 0")
            return

        if layanan_n == "Cuci Standar":
            layanan = CuciStandar()
        elif layanan_n == "Cuci Express":
            layanan = CuciExpress()
        else:
            layanan = CuciSalon()

        if jenis_k == "Motor":
            kendaraan = Motor(self.var_plat.get())
        else:
            kendaraan = Mobil(self.var_plat.get(), tipe_mobil=self.var_kategori.get())

        harga = layanan.hitung_harga(kendaraan)
        self.var_total.set(float(harga))
        self.lbl_total.config(text=f"Rp {harga:,}")
        self.update_kembalian()

    def update_kembalian(self, *args):
        try:
            bayar_str = self.var_bayar.get().strip()
            if not bayar_str:
                self._set_kembalian("Rp 0", self.C_TEXT2, self.C_SURFACE2, self.C_BORDER)
                return
            bayar    = float(bayar_str)
            total    = self.var_total.get()
            kembali  = bayar - total

            if kembali >= 0:
                self._set_kembalian(f"Rp {int(kembali):,}", self.C_TEXT, self.C_SURFACE2, self.C_BORDER)
            else:
                self._set_kembalian(f"Kurang Rp {int(abs(kembali)):,}", self.C_SURFACE, self.C_GOLD, self.C_TEXT)
        except ValueError:
            self._set_kembalian("Input tidak valid", self.C_SURFACE, self.C_GOLD, self.C_TEXT)

    def _set_kembalian(self, text, fg, bg, border):
        self.badge_kembalian.config(bg=bg, highlightbackground=border)
        self.lbl_kembalian.config(text=text, fg=fg, bg=bg)

    # ──────────────────────────────────────────────────────────
    # DATA / CRUD
    # ──────────────────────────────────────────────────────────
    def load_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.toggle_table_buttons(False)

        rows = ambil_semua_transaksi()
        total_trx     = len(rows)
        total_inc     = sum(r[5] for r in rows)
        motor_count   = sum(1 for r in rows if r[3] == "Motor")
        mobil_count   = sum(1 for r in rows if r[3] == "Mobil")

        self.lbl_stat_count.config(text=str(total_trx))
        self.lbl_stat_income.config(text=f"Rp {int(total_inc):,}")
        self.lbl_stat_motor.config(text=f"{motor_count} trx")
        self.lbl_stat_mobil.config(text=f"{mobil_count} trx")

        for i, r in enumerate(rows):
            tag = "odd" if i % 2 == 0 else "even"
            kat = r[9] if r[9] else "—"
            self.tree.insert("", "end", tags=(tag,), values=(
                r[0], r[8], r[1], r[2], r[3], kat, r[4],
                f"Rp {int(r[5]):,}", f"Rp {int(r[6]):,}", f"Rp {int(r[7]):,}"
            ))

    def reset_form(self):
        self.var_nama.set("")
        self.var_plat.set("")
        self.var_kendaraan.set("")
        self.var_kategori.set("")
        self.var_layanan.set("")
        self.var_total.set(0.0)
        self.var_bayar.set("")
        self.lbl_total.config(text="Rp 0")
        self._set_kembalian("Rp 0", self.C_TEXT2, self.C_SURFACE2, self.C_BORDER)

    def toggle_table_buttons(self, state: bool):
        s = "normal" if state else "disabled"
        self.btn_cetak.config(state=s,
                              bg=(self.C_TEXT if state else self.C_SURFACE2),
                              fg=(self.C_SURFACE if state else self.C_TEXT2))
        self.btn_hapus.config(state=s,
                              bg=(self.C_SURFACE2 if state else self.C_SURFACE2),
                              fg=(self.C_TEXT if state else self.C_TEXT2))

    def on_select_row(self, event):
        self.toggle_table_buttons(bool(self.tree.selection()))

    def aksi_simpan(self):
        nama      = self.var_nama.get().strip()
        plat      = self.var_plat.get().strip().upper()
        jenis_k   = self.var_kendaraan.get()
        kategori  = self.var_kategori.get() if jenis_k == "Mobil" else ""
        layanan_n = self.var_layanan.get()
        bayar_str = self.var_bayar.get().strip()

        if not nama:
            messagebox.showerror("Validasi", "Nama pelanggan tidak boleh kosong!")
            return
        if not plat:
            messagebox.showerror("Validasi", "Nomor plat tidak boleh kosong!")
            return
        if not jenis_k:
            messagebox.showerror("Validasi", "Pilih jenis kendaraan terlebih dahulu!")
            return
        if jenis_k == "Mobil" and not kategori:
            messagebox.showerror("Validasi", "Pilih kategori mobil terlebih dahulu!")
            return
        if not layanan_n:
            messagebox.showerror("Validasi", "Pilih paket layanan terlebih dahulu!")
            return
        try:
            bayar = float(bayar_str)
        except ValueError:
            messagebox.showerror("Validasi", "Jumlah bayar harus berupa angka!")
            return

        kendaraan = Motor(plat) if jenis_k == "Motor" else Mobil(plat, tipe_mobil=kategori)

        if layanan_n == "Cuci Standar":
            layanan = CuciStandar()
        elif layanan_n == "Cuci Express":
            layanan = CuciExpress()
        else:
            layanan = CuciSalon()

        trx = Transaksi(nama, kendaraan, layanan, bayar, kasir=self.kasir)
        valid, msg = trx.validasi()
        if not valid:
            messagebox.showerror("Validasi Gagal", msg)
            return

        sukses, pesan = simpan_transaksi(
            trx.id_transaksi, trx.nama_pelanggan, trx.kendaraan.no_plat,
            trx.kendaraan.jenis, kategori, trx.layanan.nama_layanan,
            trx.total_harga, trx.jumlah_bayar, trx.kembalian, trx.tanggal
        )

        if sukses:
            self.kasir.proses_pembayaran(trx)
            messagebox.showinfo("Sukses", "Transaksi berhasil disimpan!")
            self.reset_form()
            self.load_data()
            self.tampilkan_preview(trx)
        else:
            messagebox.showerror("Database Error", pesan)

    def aksi_hapus(self):
        sel = self.tree.selection()
        if not sel:
            return
        vals   = self.tree.item(sel[0], "values")
        trx_id = vals[0]
        nama_p = vals[2]

        if messagebox.askyesno("Konfirmasi Hapus",
                               f"Hapus transaksi '{trx_id}' atas nama {nama_p}?"):
            ok, msg = hapus_transaksi(trx_id)
            if ok:
                messagebox.showinfo("Sukses", "Transaksi berhasil dihapus.")
                self.load_data()
            else:
                messagebox.showerror("Error", msg)

    # ──────────────────────────────────────────────────────────
    # PREVIEW & PDF
    # ──────────────────────────────────────────────────────────
    def aksi_cetak(self):
        sel = self.tree.selection()
        if not sel:
            return
        vals = self.tree.item(sel[0], "values")

        trx_id, tanggal, nama, plat = vals[0], vals[1], vals[2], vals[3]
        jenis_k, kategori_n, layanan_n = vals[4], vals[5], vals[6]

        def parse(v):
            return float(v.replace("Rp ", "").replace(",", ""))

        total, bayar, kembali = parse(vals[7]), parse(vals[8]), parse(vals[9])

        kendaraan = (Motor(plat) if jenis_k == "Motor"
                     else Mobil(plat, tipe_mobil=(kategori_n if kategori_n != "—" else "")))

        if layanan_n == "Cuci Standar":
            layanan = CuciStandar()
        elif layanan_n == "Cuci Express":
            layanan = CuciExpress()
        else:
            layanan = CuciSalon()

        trx = Transaksi(nama, kendaraan, layanan, bayar, kasir=self.kasir)
        trx.id_transaksi = trx_id
        trx.tanggal      = tanggal
        trx.total_harga  = total
        trx.kembalian    = kembali

        self.tampilkan_preview(trx)

    def tampilkan_preview(self, trx):
        win = tk.Toplevel(self)
        win.title(f"Struk — {trx.id_transaksi}")
        win.geometry("500x660")
        win.resizable(False, False)
        win.configure(bg=self.C_BG)
        win.transient(self)
        win.grab_set()

        # Header
        hdr = tk.Frame(win, bg=self.C_SURFACE, height=50)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="PRATAMPIL STRUK TRANSAKSI",
                 fg=self.C_TEXT, bg=self.C_SURFACE,
                 font=("Segoe UI", 11, "bold")).pack(pady=13)
        tk.Frame(win, bg=self.C_BORDER, height=1).pack(fill="x")

        # Paper
        paper = tk.Frame(win, bg=self.C_SURFACE,
                         highlightbackground=self.C_BORDER, highlightthickness=1)
        paper.pack(fill="both", expand=True, padx=22, pady=18)

        txt = tk.Text(paper, font=("Courier New", 10),
                      bg=self.C_SURFACE, fg=self.C_TEXT,
                      relief="flat", bd=0, padx=18, pady=18)
        txt.pack(fill="both", expand=True)

        LW  = 46
        jk  = trx.kendaraan.jenis
        kat = ""
        if jk == "Mobil" and hasattr(trx.kendaraan, "tipe_mobil") and trx.kendaraan.tipe_mobil:
            kat = f" ({trx.kendaraan.tipe_mobil})"
        kasir_nm = trx.kasir.get_nama_kasir() if trx.kasir else "Admin"

        content = (
            f"{'═'*LW}\n"
            f"{'LUXE AUTO SPA'.center(LW)}\n"
            f"{'Premium Car Wash & Detailing'.center(LW)}\n"
            f"{'═'*LW}\n\n"
            f"No. Transaksi : {trx.id_transaksi}\n"
            f"Tanggal       : {trx.tanggal}\n"
            f"Pelanggan     : {trx.nama_pelanggan}\n"
            f"Kasir         : {kasir_nm}\n\n"
            f"{'─'*LW}\n"
            f"  Kendaraan   : {jk}{kat}\n"
            f"  No. Polisi  : {trx.kendaraan.no_plat}\n"
            f"{'─'*LW}\n"
            f"  Paket       : {trx.layanan.nama_layanan}\n"
            f"  Total       : Rp {int(trx.total_harga):,}\n"
            f"  Bayar       : Rp {int(trx.jumlah_bayar):,}\n"
            f"  Kembalian   : Rp {int(trx.kembalian):,}\n\n"
            f"{'═'*LW}\n"
            f"{'TERIMA KASIH ATAS KUNJUNGAN ANDA'.center(LW)}\n"
            f"{'═'*LW}\n"
        )
        txt.insert("1.0", content)
        txt.config(state="disabled")

        # Actions
        act = tk.Frame(win, bg=self.C_BG)
        act.pack(fill="x", padx=22, pady=(0, 18))
        act.columnconfigure(0, weight=1)
        act.columnconfigure(1, weight=1)
        act.columnconfigure(2, weight=1)

        self._gold_button(act, "🖨  Cetak Struk",
                          self.C_SURFACE, self.C_TEXT, self.C_GOLD_LIGHT,
                          lambda: self.aksi_cetak_struk(trx, win)).grid(
                              row=0, column=0, padx=(0, 4), sticky="ew")

        self._flat_button(act, "📥  Download PDF",
                          self.C_SURFACE2, self.C_TEXT, self.C_BORDER,
                          lambda: self.aksi_download_struk(trx)).grid(
                              row=0, column=1, padx=4, sticky="ew")

        self._flat_button(act, "Tutup",
                          self.C_SURFACE2, self.C_TEXT2, self.C_BORDER,
                          win.destroy).grid(row=0, column=2, padx=(4, 0), sticky="ew")

    def aksi_download_struk(self, trx):
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")],
            initialfile=f"struk_{trx.id_transaksi}.pdf",
            title="Simpan Struk PDF"
        )
        if path:
            try:
                PDFGenerator().generate_pdf(trx, path)
                messagebox.showinfo("Sukses", f"PDF disimpan ke:\n{path}")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def aksi_cetak_struk(self, trx, win=None):
        fname = f"struk_{trx.id_transaksi}.pdf"
        try:
            PDFGenerator().generate_pdf(trx, fname)
            messagebox.showinfo("Cetak Sukses",
                                f"PDF dicetak ke:\n{os.path.abspath(fname)}")
            if win:
                win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    app = KasirApp()
    app.mainloop()
