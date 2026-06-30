# ============================================================
#  SmartPlan — Rule-Based Engine
#  Menentukan prioritas tugas menggunakan IF-THEN rules
# ============================================================

from knowledge_base import RULES_PRIORITAS, DURASI_DEFAULT
from datetime import datetime, date


def hitung_deadline_hari(deadline_str: str) -> int:
    """Hitung selisih hari antara hari ini dan deadline."""
    try:
        deadline = datetime.strptime(deadline_str, "%Y-%m-%d").date()
        hari_ini = date.today()
        selisih = (deadline - hari_ini).days
        return max(selisih, 0)
    except ValueError:
        return 99  # jika format salah, anggap jauh


def tentukan_prioritas(tugas: dict) -> dict:
    """
    Rule-Based Reasoning:
    Terapkan IF-THEN rules untuk menentukan prioritas dan skor tugas.
    
    Input : dict tugas {"nama", "deadline", "tipe", "durasi"}
    Output: dict tugas yang sudah dilengkapi prioritas dan skor
    """
    deadline_hari = hitung_deadline_hari(tugas["deadline"])
    tugas["deadline_hari"] = deadline_hari

    # Terapkan rules satu per satu (urutan penting — dari paling ketat)
    for rule in RULES_PRIORITAS:
        kondisi = rule["kondisi"]

        # Evaluasi kondisi rule secara dinamis
        if eval(kondisi, {"deadline_hari": deadline_hari}):
            tugas["prioritas"] = rule["prioritas"]
            tugas["skor"]      = rule["skor"]
            tugas["alasan"]    = f"Deadline {deadline_hari} hari lagi → {rule['prioritas']}"
            break

    # Tambahkan estimasi durasi jika belum ada
    if "durasi" not in tugas or tugas["durasi"] is None:
        tipe = tugas.get("tipe", "tugas_mandiri")
        tugas["durasi"] = DURASI_DEFAULT.get(tipe, 1.0)

    return tugas


def proses_semua_tugas(daftar_tugas: list) -> list:
    """
    Proses seluruh daftar tugas dengan rule engine,
    lalu urutkan berdasarkan skor prioritas (tertinggi duluan).
    """
    hasil = []
    for tugas in daftar_tugas:
        tugas_terproses = tentukan_prioritas(tugas.copy())
        hasil.append(tugas_terproses)

    # Urutkan: skor tertinggi → deadline terdekat → nama
    hasil.sort(key=lambda t: (-t["skor"], t["deadline_hari"], t["nama"]))
    return hasil


def tampilkan_prioritas(daftar_tugas: list):
    """Cetak hasil prioritas ke terminal dengan format rapi."""
    print("\n" + "="*55)
    print("  HASIL ANALISIS PRIORITAS TUGAS (Rule-Based Engine)")
    print("="*55)
    for i, t in enumerate(daftar_tugas, 1):
        print(f"\n[{i}] {t['nama']}")
        print(f"     Tipe      : {t.get('tipe', '-')}")
        print(f"     Deadline  : {t['deadline']} ({t['deadline_hari']} hari lagi)")
        print(f"     Prioritas : {t['prioritas']}")
        print(f"     Durasi    : {t['durasi']} jam")
        print(f"     Alasan    : {t['alasan']}")
    print("="*55)


# ---- TEST MANDIRI ----
if __name__ == "__main__":
    contoh_tugas = [
        {"nama": "Laporan Praktikum",  "deadline": "2025-06-03", "tipe": "laporan"},
        {"nama": "Project Coding",     "deadline": "2025-06-07", "tipe": "coding"},
        {"nama": "Slide Presentasi",   "deadline": "2025-06-10", "tipe": "presentasi"},
        {"nama": "Tugas Mandiri MTK",  "deadline": "2025-06-15", "tipe": "tugas_mandiri"},
    ]

    hasil = proses_semua_tugas(contoh_tugas)
    tampilkan_prioritas(hasil)
