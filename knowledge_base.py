# ============================================================
#  SmartPlan — Knowledge Base
#  Berisi data profil mahasiswa, kegiatan rutin, dan aturan
# ============================================================

# --- PROFIL MAHASISWA ---
PROFIL = {
    "nama": "Mahasiswa",
    "jam_kuliah_mulai": "07:30",
    "jam_kuliah_selesai": "17:20",
    "jam_tidur_mulai": "23:00",
    "jam_tidur_selesai": "05:00",
    "max_belajar_berturutan": 2,    # jam
    "max_belajar_perhari": 6,       # jam
    "min_istirahat": 20,            # menit
}

# --- KEGIATAN RUTIN HARIAN (tidak bisa dipindah) ---
KEGIATAN_RUTIN = [
    {"nama": "Ibadah subuh",   "mulai": "05:00", "selesai": "05:30", "fixed": True},
    {"nama": "Olahraga",       "mulai": "06:00", "selesai": "07:00", "fixed": True},
    {"nama": "Kuliah",         "mulai": "07:30", "selesai": "17:20", "fixed": True},
    {"nama": "Ibadah magrib",  "mulai": "17:30", "selesai": "18:00", "fixed": True},
    {"nama": "Makan malam",    "mulai": "18:00", "selesai": "18:30", "fixed": True},
    {"nama": "Organisasi",     "mulai": "18:30", "selesai": "20:00", "fixed": True},
    {"nama": "Les/Pelatihan",  "mulai": "20:00", "selesai": "21:30", "fixed": False},  # tidak selalu ada
    {"nama": "Ibadah isya",    "mulai": "21:30", "selesai": "22:00", "fixed": True},
]

# --- SLOT WAKTU BEBAS (bisa diisi tugas/belajar) ---
# Dihitung dari celah antara kegiatan rutin
SLOT_BEBAS = [
    {"mulai": "22:00", "selesai": "23:00"},  # malam setelah isya
]

# --- ATURAN PRIORITAS TUGAS ---
# Format: (kondisi, prioritas, skor)
# Skor dipakai greedy search — semakin tinggi skor, semakin didahulukan
RULES_PRIORITAS = [
    {"kondisi": "deadline_hari <= 1", "prioritas": "DARURAT",  "skor": 100},
    {"kondisi": "deadline_hari <= 3", "prioritas": "TINGGI",   "skor": 75},
    {"kondisi": "deadline_hari <= 7", "prioritas": "SEDANG",   "skor": 50},
    {"kondisi": "deadline_hari > 7",  "prioritas": "RENDAH",   "skor": 25},
]

# --- ESTIMASI DURASI BERDASARKAN TIPE TUGAS (jam) ---
DURASI_DEFAULT = {
    "laporan":       2.0,
    "coding":        3.0,
    "presentasi":    2.0,
    "tugas_mandiri": 1.0,
}

# --- CONSTRAINTS KERAS (tidak boleh dilanggar) ---
CONSTRAINTS = {
    "waktu_terlarang": [
        {"mulai": "07:30", "selesai": "17:20", "alasan": "Jam kuliah"},
        {"mulai": "23:00", "selesai": "05:00", "alasan": "Jam tidur"},
    ],
    "max_belajar_berturutan": 2,    # jam — harus istirahat setelahnya
    "max_belajar_perhari":    6,    # jam — batas total belajar per hari
    "min_istirahat_menit":    20,   # menit — jeda wajib antar sesi belajar
    "no_overlap":             True, # satu slot = satu kegiatan
}

