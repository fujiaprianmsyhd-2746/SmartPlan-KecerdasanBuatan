# ============================================================
#  SmartPlan — Planner (v2: Multi-Hari)
# ============================================================

from datetime import date, timedelta
from knowledge_base import KEGIATAN_RUTIN
from rule_engine    import proses_semua_tugas
from csp_solver     import (bangun_slot_terpakai, cari_slot_bebas,
                             str_ke_menit, menit_ke_str)

NAMA_HARI = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]

def nama_hari(tgl: date) -> str:
    return NAMA_HARI[tgl.weekday()]

def adalah_hari_kuliah(tgl: date) -> bool:
    return tgl.weekday() < 5


def buat_jadwal_multihari(daftar_tugas: list,
                           ada_les: bool = False,
                           maks_hari: int = 7) -> dict:
    tugas_terurut  = proses_semua_tugas(daftar_tugas)
    jadwal_per_hari = {}
    belajar_per_hari = {}
    slot_per_hari   = {}
    hari_ini = date.today()

    def get_slot(tgl: date) -> list:
        key = str(tgl)
        if key not in slot_per_hari:
            slot_per_hari[key]    = bangun_slot_terpakai(
                                        hari_kuliah=adalah_hari_kuliah(tgl),
                                        ada_les=ada_les)
            belajar_per_hari[key] = 0.0
            jadwal_per_hari[key]  = []
        return slot_per_hari[key]

    tidak_terjadwal = []

    for tugas in tugas_terurut:
        terjadwal = False
        for delta in range(maks_hari):
            tgl   = hari_ini + timedelta(days=delta)
            key   = str(tgl)
            slot  = get_slot(tgl)
            total = belajar_per_hari.get(key, 0.0)

            mulai, selesai = cari_slot_bebas(tugas["durasi"], slot, total)
            if mulai is None:
                continue

            slot.append({"nama": tugas["nama"],
                          "mulai": str_ke_menit(mulai),
                          "selesai": str_ke_menit(selesai)})
            belajar_per_hari[key] = total + tugas["durasi"]

            jadwal_per_hari[key].append({
                "nama": tugas["nama"], "mulai": mulai, "selesai": selesai,
                "tipe": "tugas", "prioritas": tugas["prioritas"],
                "alasan": tugas["alasan"], "hari": nama_hari(tgl),
                "tanggal": key, "status": "TERJADWAL",
            })

            if tugas["durasi"] >= 2:
                im = selesai
                ie = menit_ke_str(str_ke_menit(selesai) + 20)
                slot.append({"nama": "Istirahat",
                              "mulai": str_ke_menit(im),
                              "selesai": str_ke_menit(ie)})
                jadwal_per_hari[key].append({
                    "nama": "Istirahat (otomatis)", "mulai": im, "selesai": ie,
                    "tipe": "istirahat", "prioritas": "-",
                    "alasan": "Sisipan otomatis setelah belajar >= 2 jam",
                    "hari": nama_hari(tgl), "tanggal": key, "status": "TERJADWAL",
                })

            terjadwal = True
            break

        if not terjadwal:
            tidak_terjadwal.append({
                "nama": tugas["nama"], "status": "TIDAK TERJADWAL",
                "alasan": f"Tidak ada slot dalam {maks_hari} hari ke depan",
            })

    for tgl_str, items in jadwal_per_hari.items():
        tgl = date.fromisoformat(tgl_str)
        for kr in KEGIATAN_RUTIN:
            if kr["nama"] == "Kuliah" and not adalah_hari_kuliah(tgl):
                continue
            if kr["nama"] == "Les/Pelatihan" and not ada_les:
                continue
            items.append({
                "nama": kr["nama"], "mulai": kr["mulai"], "selesai": kr["selesai"],
                "tipe": "rutin", "prioritas": "FIXED",
                "alasan": "Kegiatan rutin harian", "hari": nama_hari(tgl),
                "tanggal": tgl_str, "status": "TERJADWAL",
            })

    for key in jadwal_per_hari:
        jadwal_per_hari[key].sort(key=lambda x: str_ke_menit(x["mulai"]))

    if tidak_terjadwal:
        jadwal_per_hari["tidak_terjadwal"] = tidak_terjadwal

    return jadwal_per_hari


def tampilkan_jadwal_multihari(jadwal: dict):
    print("\n" + "="*60)
    print("      SMARTPLAN — JADWAL OPTIMAL MULTI-HARI")
    print("="*60)
    ikon = {"tugas": "[TUGAS]", "istirahat": "[BREAK]", "rutin": "[RUTIN]"}
    total_tugas = 0

    for tgl_str, items in jadwal.items():
        if tgl_str == "tidak_terjadwal":
            continue
        tgl   = date.fromisoformat(tgl_str)
        hari  = NAMA_HARI[tgl.weekday()]
        jenis = "Akhir Pekan" if tgl.weekday() >= 5 else "Hari Kuliah"
        print(f"\n{'─'*60}")
        print(f"  {hari.upper()}, {tgl_str}  [{jenis}]")
        print(f"{'─'*60}")
        for item in items:
            label = ikon.get(item["tipe"], "[?]")
            print(f"\n{label} {item['nama']}")
            print(f"   Waktu     : {item['mulai']} - {item['selesai']}")
            if item["prioritas"] not in ("-", "FIXED"):
                print(f"   Prioritas : {item['prioritas']}")
            print(f"   Alasan    : {item['alasan']}")
            if item["tipe"] == "tugas":
                total_tugas += 1

    if "tidak_terjadwal" in jadwal:
        print(f"\n{'─'*60}")
        print("  TUGAS TIDAK TERJADWAL:")
        for item in jadwal["tidak_terjadwal"]:
            print(f"  - {item['nama']}: {item['alasan']}")

    print("\n" + "="*60)
    print(f"  Total tugas berhasil dijadwalkan : {total_tugas}")
    print("="*60)


if __name__ == "__main__":
    contoh_tugas = [
        {"nama": "Laporan Praktikum",  "deadline": "2026-06-05", "tipe": "laporan"},
        {"nama": "Project Coding",     "deadline": "2026-06-08", "tipe": "coding"},
        {"nama": "Slide Presentasi",   "deadline": "2026-06-10", "tipe": "presentasi"},
        {"nama": "Tugas Mandiri MTK",  "deadline": "2026-06-12", "tipe": "tugas_mandiri"},
    ]
    jadwal = buat_jadwal_multihari(contoh_tugas, ada_les=False, maks_hari=7)
    tampilkan_jadwal_multihari(jadwal)
