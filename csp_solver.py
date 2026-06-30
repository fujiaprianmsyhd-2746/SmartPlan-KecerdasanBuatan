# ============================================================
#  SmartPlan — CSP Solver (v2: aware hari kuliah/akhir pekan)
# ============================================================

from knowledge_base import KEGIATAN_RUTIN, CONSTRAINTS


def str_ke_menit(waktu_str: str) -> int:
    h, m = map(int, waktu_str.split(":"))
    return h * 60 + m


def menit_ke_str(menit: int) -> str:
    menit = menit % (24 * 60)
    return f"{menit // 60:02d}:{menit % 60:02d}"


def cek_overlap(m1: int, s1: int, m2: int, s2: int) -> bool:
    return not (s1 <= m2 or s2 <= m1)


def bangun_slot_terpakai(hari_kuliah: bool = True, ada_les: bool = False) -> list:
    """
    CSP — bangun peta slot terpakai.
    hari_kuliah=False → blok jam kuliah tidak dimasukkan (akhir pekan).
    """
    slot = []

    # Kegiatan rutin
    for kr in KEGIATAN_RUTIN:
        if kr["nama"] == "Kuliah" and not hari_kuliah:
            continue
        if kr["nama"] == "Les/Pelatihan" and not ada_les:
            continue
        slot.append({
            "nama"   : kr["nama"],
            "mulai"  : str_ke_menit(kr["mulai"]),
            "selesai": str_ke_menit(kr["selesai"]),
        })

    # Jam tidur dari constraints
    for wt in CONSTRAINTS["waktu_terlarang"]:
        # "Jam kuliah" dari constraints hanya berlaku saat hari kuliah
        if wt["alasan"] == "Jam kuliah" and not hari_kuliah:
            continue
        m = str_ke_menit(wt["mulai"])
        s = str_ke_menit(wt["selesai"])
        if m > s:   # melewati tengah malam
            slot.append({"nama": wt["alasan"], "mulai": m,  "selesai": 24*60})
            slot.append({"nama": wt["alasan"], "mulai": 0,  "selesai": s})
        else:
            slot.append({"nama": wt["alasan"], "mulai": m, "selesai": s})

    return slot


def cek_slot_valid(mulai: int, selesai: int, slot_terpakai: list) -> tuple:
    """Return (valid, alasan)."""
    for slot in slot_terpakai:
        if cek_overlap(mulai, selesai, slot["mulai"], slot["selesai"]):
            return False, f"Bentrok dengan '{slot['nama']}'"

    durasi_jam = (selesai - mulai) / 60
    if durasi_jam > CONSTRAINTS["max_belajar_berturutan"]:
        return False, f"Melebihi batas belajar berturutan ({CONSTRAINTS['max_belajar_berturutan']} jam)"

    if selesai > str_ke_menit("23:00"):
        return False, "Melewati jam tidur (23:00)"

    return True, "OK"


def cari_slot_bebas(durasi_jam: float, slot_terpakai: list,
                    belajar_hari_ini: float) -> tuple:
    """
    Greedy Search: cari slot kosong PERTAMA yang valid.
    Return (mulai_str, selesai_str) atau (None, None).
    """
    if belajar_hari_ini >= CONSTRAINTS["max_belajar_perhari"]:
        return None, None

    durasi_menit = int(durasi_jam * 60)
    istirahat    = CONSTRAINTS["min_istirahat_menit"]
    terurut      = sorted(slot_terpakai, key=lambda s: s["mulai"])

    waktu_cek = str_ke_menit("05:00")

    for slot in terurut:
        celah_mulai   = waktu_cek
        celah_selesai = slot["mulai"] - istirahat

        if celah_selesai - celah_mulai >= durasi_menit:
            valid, _ = cek_slot_valid(celah_mulai, celah_mulai + durasi_menit, slot_terpakai)
            if valid:
                return menit_ke_str(celah_mulai), menit_ke_str(celah_mulai + durasi_menit)

        waktu_cek = slot["selesai"] + istirahat

    # Cek celah setelah slot terakhir
    candidate_selesai = waktu_cek + durasi_menit
    valid, _ = cek_slot_valid(waktu_cek, candidate_selesai, slot_terpakai)
    if valid:
        return menit_ke_str(waktu_cek), menit_ke_str(candidate_selesai)

    return None, None


def tampilkan_slot_terpakai(slot_terpakai: list):
    print("\n--- Slot Waktu Terpakai ---")
    for s in sorted(slot_terpakai, key=lambda x: x["mulai"]):
        print(f"  {menit_ke_str(s['mulai'])} - {menit_ke_str(s['selesai'])}  → {s['nama']}")


if __name__ == "__main__":
    print("=== Hari Kuliah ===")
    s1 = bangun_slot_terpakai(hari_kuliah=True)
    tampilkan_slot_terpakai(s1)
    m, e = cari_slot_bebas(2.0, s1, 0)
    print(f"Slot 2 jam: {m} - {e}")

    print("\n=== Akhir Pekan ===")
    s2 = bangun_slot_terpakai(hari_kuliah=False)
    tampilkan_slot_terpakai(s2)
    m2, e2 = cari_slot_bebas(2.0, s2, 0)
    print(f"Slot 2 jam: {m2} - {e2}")
    m3, e3 = cari_slot_bebas(3.0, s2, 0)
    print(f"Slot 3 jam: {m3} - {e3}")
