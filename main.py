# ============================================================
#  SmartPlan — Main Chatbot
#  Antarmuka chatbot teks untuk interaksi dengan mahasiswa
# ============================================================

from planner import buat_jadwal_multihari, tampilkan_jadwal_multihari
from rule_engine import proses_semua_tugas, tampilkan_prioritas

BANNER = """
╔══════════════════════════════════════════════╗
║         SMARTPLAN — AI Study Planner         ║
║   Berbasis Rule-Based AI + CSP + Planning    ║
║          + Greedy Search (Symbolic AI)       ║
╚══════════════════════════════════════════════╝
Ketik 'help' untuk melihat perintah tersedia.
"""

HELP_TEXT = """
Perintah yang tersedia:
  tambah tugas   → Tambahkan tugas baru
  lihat tugas    → Lihat semua tugas yang sudah diinput
  buat jadwal    → Buat jadwal harian optimal
  prioritas      → Analisis prioritas semua tugas
  hapus tugas    → Hapus tugas dari daftar
  reset          → Hapus semua tugas
  help           → Tampilkan bantuan ini
  keluar         → Keluar dari SmartPlan
"""


def input_tugas_baru() -> dict:
    """Dialog untuk menginput satu tugas baru."""
    print("\n--- Tambah Tugas Baru ---")
    nama     = input("Nama tugas          : ").strip()
    deadline = input("Deadline (YYYY-MM-DD): ").strip()
    print("Tipe tugas: laporan / coding / presentasi / tugas_mandiri")
    tipe     = input("Tipe tugas          : ").strip().lower()
    durasi_i = input("Durasi estimasi (jam, kosongkan = otomatis): ").strip()
    durasi   = float(durasi_i) if durasi_i else None

    return {
        "nama"    : nama,
        "deadline": deadline,
        "tipe"    : tipe,
        "durasi"  : durasi,
    }


def jalankan_chatbot():
    """Loop utama chatbot SmartPlan."""
    print(BANNER)
    daftar_tugas = []

    while True:
        try:
            user_input = input("\nSmartPlan > ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            print("\n\nSampai jumpa! Tetap semangat belajar! 💪")
            break

        if user_input in ("keluar", "exit", "quit"):
            print("Sampai jumpa! Tetap semangat belajar! 💪")
            break

        elif user_input == "help":
            print(HELP_TEXT)

        elif user_input == "tambah tugas":
            tugas = input_tugas_baru()
            daftar_tugas.append(tugas)
            print(f"\n✓ Tugas '{tugas['nama']}' berhasil ditambahkan!")

        elif user_input == "lihat tugas":
            if not daftar_tugas:
                print("\nBelum ada tugas. Ketik 'tambah tugas' untuk menambahkan.")
            else:
                print(f"\nDaftar tugas ({len(daftar_tugas)} tugas):")
                for i, t in enumerate(daftar_tugas, 1):
                    print(f"  [{i}] {t['nama']} — deadline: {t['deadline']} — tipe: {t['tipe']}")

        elif user_input == "prioritas":
            if not daftar_tugas:
                print("\nBelum ada tugas untuk dianalisis.")
            else:
                hasil = proses_semua_tugas(daftar_tugas)
                tampilkan_prioritas(hasil)

        elif user_input == "buat jadwal":
            if not daftar_tugas:
                print("\nBelum ada tugas. Ketik 'tambah tugas' dulu ya!")
            else:
                ada_les = input("Apakah ada les/pelatihan hari ini? (ya/tidak): ").strip().lower()
                # Ganti dengan fungsi yang benar:
                jadwal = buat_jadwal_multihari(daftar_tugas, ada_les=(ada_les == "ya"))
                tampilkan_jadwal_multihari(jadwal)
                
        elif user_input == "hapus tugas":
            if not daftar_tugas:
                print("\nBelum ada tugas.")
            else:
                for i, t in enumerate(daftar_tugas, 1):
                    print(f"  [{i}] {t['nama']}")
                pilih = input("Nomor tugas yang dihapus: ").strip()
                if pilih.isdigit() and 1 <= int(pilih) <= len(daftar_tugas):
                    dihapus = daftar_tugas.pop(int(pilih) - 1)
                    print(f"✓ Tugas '{dihapus['nama']}' dihapus.")
                else:
                    print("Nomor tidak valid.")

        elif user_input == "reset":
            daftar_tugas = []
            print("✓ Semua tugas dihapus.")

        elif user_input == "":
            continue

        else:
            print(f"Perintah '{user_input}' tidak dikenal. Ketik 'help' untuk bantuan.")


if __name__ == "__main__":
    jalankan_chatbot()
