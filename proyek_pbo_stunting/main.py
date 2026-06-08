"""
main.py - CLI interaktif untuk Analisis Stunting Balita
Proyek PBO: Analisis Stunting Balita Indonesia
"""

import os
from repository import BalitaRepository
from service    import StuntingService
from patterns   import AppLogger, AnalyzerFactory, setup_event_system


def baris(char="═", n=56): print(char * n)
def judul(teks): baris(); print(f"  {teks}"); baris()
def sub(teks): print(f"\n  ── {teks}")
def cetak_persen(label, nilai, total=0, count=0):
    bar = "█" * int(nilai/2) + "░" * (25 - int(nilai/2))
    extra = f"  ({count:,}/{total:,})" if total else ""
    print(f"  {label:<24} {bar}  {nilai:.1f}%{extra}")


def tampil_overall(service):
    judul("STATISTIK KESELURUHAN DATASET")
    s = service.overall_stats()
    print(f"\n  Total data balita  : {s['total']:,}")
    print(f"  Stunting           : {s['stunting']:,} ({s['stunting_rate']}%)")
    print(f"  Severely stunting  : {s['severely_stunting']:,} ({s['severe_rate']}%)")
    print(f"  Normal / Tinggi    : {s['normal']:,}")
    sub("Insight Otomatis")
    for i, insight in enumerate(service.full_report()["insight"], 1):
        print(f"  {i}. {insight}")


def tampil_gender(service):
    judul("ANALISIS BERDASARKAN JENIS KELAMIN")
    hasil = service.analisis_gender()
    sub("Stunting Rate per Gender")
    for gender, data in hasil.items():
        cetak_persen(gender.title(), data["stunting_rate"], data["total"], data["stunting"])
    print()
    for gender, data in hasil.items():
        print(f"  {gender.title():<15} | Total: {data['total']:>7,} | "
              f"Stunting: {data['stunting']:>6,} | Severe: {data['severely_stunting']:>6,}")


def tampil_umur(service):
    judul("ANALISIS BERDASARKAN KELOMPOK UMUR")
    hasil = service.analisis_umur()
    sub("Stunting Rate per Kelompok Umur")
    for kelompok, data in hasil.items():
        cetak_persen(kelompok, data["stunting_rate"], data["total"], data["stunting"])
    sub("Rata-rata Tinggi Badan per Kelompok")
    print(f"  {'Kelompok':<18} {'Rata-rata TB':>14}")
    print(f"  {'─'*18} {'─'*14}")
    for kelompok, data in hasil.items():
        print(f"  {kelompok:<18} {data['rata_tb']:>12.1f} cm")


def tampil_status(service):
    judul("ANALISIS DISTRIBUSI STATUS GIZI")
    hasil = service.analisis_status()
    sub("Distribusi Status Gizi")
    for status, info in hasil["distribusi"].items():
        cetak_persen(status.title(), info["persentase"])
    sub("Statistik Tinggi Badan")
    print(f"  Rata-rata TB  : {hasil['rata_tb']:.1f} cm")
    print(f"  TB Minimum    : {hasil['min_tb']:.1f} cm")
    print(f"  TB Maksimum   : {hasil['max_tb']:.1f} cm")


def tampil_factory_demo(service):
    judul("DEMO FACTORY PATTERN — Pilih Analyzer Dinamis")
    tersedia = AnalyzerFactory.tipe_tersedia()
    print(f"\n  Tipe analyzer tersedia : {', '.join(tersedia)}")
    tipe = input("\n  Masukkan tipe analyzer: ").strip().lower()
    try:
        hasil = service.analisis_by_tipe(tipe)
        print(f"\n  Hasil analisis '{tipe}':")
        for key, val in list(hasil.items())[:5]:
            print(f"    {key}: {val}")
    except ValueError as e:
        print(f"\n  ✖ {e}")


def tampil_grafik(service):
    judul("GENERATE VISUALISASI GRAFIK")
    print("\n  Membuat 4 grafik, harap tunggu...")
    try:
        files = service.buat_semua_grafik("output_grafik")
        print("\n  Grafik berhasil disimpan:")
        for f in files:
            print(f"    ✔  {f}")
    except Exception as e:
        print(f"\n  ✖ Gagal: {e}")


def tampil_log(logger):
    judul("DEMO SINGLETON — Riwayat Log AppLogger")
    print(f"\n  Total entri log: {logger.get_log_count()}")
    print(f"  (Semua log dari satu instance yang sama)\n")
    for entry in logger.get_all_logs()[-15:]:
        print(f"  {entry}")


def tampil_statistik_observer(statistik_obs):
    judul("DEMO OBSERVER — Statistik Penggunaan Program")
    print("\n  StatistikObserver mencatat semua event otomatis:")
    statistik_obs.tampilkan()


def export_json(service):
    judul("EXPORT LAPORAN KE JSON")
    path = service.export_json("laporan_stunting.json")
    print(f"\n  ✔ Laporan disimpan ke: {path}")


def jalankan_test():
    judul("JALANKAN UNIT TEST")
    print()
    os.system("python -m pytest test_stunting.py -v")


def muat_data(bus):
    csv_candidates = ["stunting_data.csv", "data_stunting.csv",
                      "stunting-balita-detection.csv", "data.csv"]
    nama = next((n for n in csv_candidates if os.path.exists(n)), "")

    baris("═", 56)
    print("  STUNTING BALITA ANALYSIS SYSTEM")
    print("  Proyek PBO 2026 — OOP + Design Patterns")
    baris("═", 56)
    print("  Patterns aktif: Singleton | Observer | Factory")
    baris("─", 56)

    if not nama:
        print("\n  Dataset tidak ditemukan secara otomatis.")
        nama = input("  Masukkan path file CSV: ").strip()
        if not nama or not os.path.exists(nama):
            print("  ✖ File tidak ditemukan.")
            return None

    repo = BalitaRepository()
    print(f"\n  Loading: {nama} ...", end=" ", flush=True)
    try:
        n = repo.load_csv(nama)
    except Exception as e:
        print(f"\n  ✖ Gagal load data: {e}")
        return None

    print(f"✔ {n:,} data dimuat.")
    if repo.get_info()["skipped"]:
        print(f"  ⚠  {repo.get_info()['skipped']} baris dilewati.")
    return StuntingService(repo, event_bus=bus)


def menu_utama(service, logger, statistik_obs):
    menu = {
        "1": ("Statistik Keseluruhan",                   lambda: tampil_overall(service)),
        "2": ("Analisis berdasarkan Gender",             lambda: tampil_gender(service)),
        "3": ("Analisis berdasarkan Kelompok Umur",      lambda: tampil_umur(service)),
        "4": ("Analisis Distribusi Status Gizi",         lambda: tampil_status(service)),
        "5": ("Generate Grafik Visualisasi",             lambda: tampil_grafik(service)),
        "6": ("Demo Factory Pattern", lambda: tampil_factory_demo(service)),
        "7": ("Demo Singleton — Riwayat Log",            lambda: tampil_log(logger)),
        "8": ("Demo Observer — Statistik Penggunaan",    lambda: tampil_statistik_observer(statistik_obs)),
        "E": ("Export Laporan ke JSON",                  lambda: export_json(service)),
        "T": ("Jalankan Unit Test",                      jalankan_test),
        "0": ("Keluar",                                  None),
    }
    while True:
        print("\n"); baris("─", 56); print("  MENU UTAMA"); baris("─", 56)
        for key, (label, _) in menu.items():
            print(f"  [{key}] {label}")
        print("\n  - = Demo design pattern"); baris("─", 56)

        pilihan = input("\n  Pilih menu: ").strip().upper()
        if pilihan == "0":
            print("\n  Terima kasih. Program selesai.\n"); break
        elif pilihan in menu:
            _, handler = menu[pilihan]
            print()
            handler() if handler != jalankan_test else handler()
        else:
            print("  ✖ Pilihan tidak valid.")
        input("\n  [Enter] untuk kembali ke menu...")

    
def main():
    logger = AppLogger()
    logger.info("Program dimulai.")
    bus, statistik_obs = setup_event_system()
    logger.info("Event system aktif — 3 observer terdaftar.")
    service = muat_data(bus)
    if service:
        menu_utama(service, logger, statistik_obs)


if __name__ == "__main__":
    main()
