"""
test_stunting.py - Unit Test untuk proyek PBO Analisis Stunting Balita
Dataset: 4 kolom (Umur, Jenis Kelamin, Tinggi Badan, Status Gizi)
Jalankan: python -m pytest test_stunting.py -v
"""

import os, csv, tempfile, pytest
from model      import Balita
from repository import BalitaRepository
from analyzer   import BaseAnalyzer, GenderAnalyzer, AgeAnalyzer, StatusGiziAnalyzer
from service    import StuntingService


# ════════════════════════════════════════════════════════════════
# FIXTURES
# ════════════════════════════════════════════════════════════════

@pytest.fixture
def sampel_data() -> list[Balita]:
    return [
        Balita(1,  6,  "laki-laki",  65.0, "normal"),
        Balita(2,  10, "laki-laki",  68.0, "stunted"),
        Balita(3,  18, "perempuan",  72.0, "stunted"),
        Balita(4,  24, "laki-laki",  75.0, "severely stunted"),
        Balita(5,  30, "perempuan",  82.0, "normal"),
        Balita(6,  36, "laki-laki",  85.0, "normal"),
        Balita(7,  42, "perempuan",  88.0, "stunted"),
        Balita(8,  48, "laki-laki",  91.0, "tinggi"),
        Balita(9,  54, "perempuan",  93.0, "severely stunted"),
        Balita(10, 60, "laki-laki",  95.0, "normal"),
    ]


@pytest.fixture
def csv_tempfile(sampel_data) -> str:
    fd, path = tempfile.mkstemp(suffix=".csv")
    with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "Umur (bulan)", "Jenis Kelamin", "Tinggi Badan (cm)", "Status Gizi"
        ])
        writer.writeheader()
        for b in sampel_data:
            writer.writerow({
                "Umur (bulan)"      : b.umur,
                "Jenis Kelamin"     : b.jenis_kelamin,
                "Tinggi Badan (cm)" : b.tinggi_badan,
                "Status Gizi"       : b.status_gizi,
            })
    yield path
    os.unlink(path)


@pytest.fixture
def repo_loaded(csv_tempfile) -> BalitaRepository:
    repo = BalitaRepository()
    repo.load_csv(csv_tempfile)
    return repo


@pytest.fixture
def service(repo_loaded) -> StuntingService:
    return StuntingService(repo_loaded)


# ════════════════════════════════════════════════════════════════
# TEST 1-8: model.py
# ════════════════════════════════════════════════════════════════

class TestBalita:

    def test_01_buat_objek_valid(self):
        b = Balita(1, 24, "laki-laki", 80.0, "stunted")
        assert b.id == 1 and b.umur == 24

    def test_02_is_stunting_true(self):
        b = Balita(2, 20, "perempuan", 73.0, "stunted")
        assert b.is_stunting() is True

    def test_03_is_severely_stunting(self):
        b = Balita(3, 30, "laki-laki", 75.0, "severely stunted")
        assert b.is_severely_stunting() is True
        assert b.is_stunting() is True

    def test_04_normal_bukan_stunting(self):
        assert Balita(4, 36, "perempuan", 88.0, "normal").is_stunting() is False
        assert Balita(5, 36, "perempuan", 95.0, "tinggi").is_stunting() is False

    def test_05_kelompok_umur_benar(self):
        assert Balita(6,  6,  "laki-laki", 65.0, "normal").kelompok_umur() == "0-12 bulan"
        assert Balita(7,  20, "laki-laki", 75.0, "normal").kelompok_umur() == "13-24 bulan"
        assert Balita(8,  30, "perempuan", 82.0, "normal").kelompok_umur() == "25-36 bulan"
        assert Balita(9,  45, "perempuan", 90.0, "normal").kelompok_umur() == "37-48 bulan"
        assert Balita(10, 55, "laki-laki", 94.0, "normal").kelompok_umur() == "49-60 bulan"

    def test_06_validasi_umur_negatif(self):
        with pytest.raises(ValueError):
            Balita(11, -1, "laki-laki", 70.0, "normal")

    def test_07_validasi_tinggi_nol(self):
        with pytest.raises(ValueError):
            Balita(12, 12, "perempuan", 0.0, "normal")

    def test_08_validasi_gender_tidak_valid(self):
        with pytest.raises(ValueError):
            Balita(13, 12, "unknown", 68.0, "normal")


# ════════════════════════════════════════════════════════════════
# TEST 9-11: repository.py
# ════════════════════════════════════════════════════════════════

class TestRepository:

    def test_09_load_csv_berhasil(self, csv_tempfile):
        repo = BalitaRepository()
        n = repo.load_csv(csv_tempfile)
        assert n == 10

    def test_10_get_stunting(self, repo_loaded):
        stunting = repo_loaded.get_stunting()
        assert all(b.is_stunting() for b in stunting)
        assert len(stunting) > 0

    def test_11_filter_by_gender(self, repo_loaded):
        lk = repo_loaded.filter_by_gender("laki-laki")
        assert all(b.jenis_kelamin == "laki-laki" for b in lk)


# ════════════════════════════════════════════════════════════════
# TEST 12-18: analyzer.py
# ════════════════════════════════════════════════════════════════

class TestAnalyzer:

    def test_12_gender_analyzer_struktur(self, sampel_data):
        hasil = GenderAnalyzer(sampel_data).analyze()
        assert "laki-laki" in hasil and "perempuan" in hasil
        assert "stunting_rate" in hasil["laki-laki"]

    def test_13_stunting_rate_antara_0_1(self, sampel_data):
        rate = GenderAnalyzer(sampel_data).get_stunting_rate()
        assert 0.0 <= rate <= 1.0

    def test_14_age_analyzer_semua_kelompok(self, sampel_data):
        hasil = AgeAnalyzer(sampel_data).analyze()
        for kelompok, data in hasil.items():
            assert "total" in data and "stunting_rate" in data

    def test_15_status_gizi_analyzer_struktur(self, sampel_data):
        hasil = StatusGiziAnalyzer(sampel_data).analyze()
        assert "distribusi" in hasil and "rata_tb" in hasil

    def test_16_base_analyzer_abstract(self):
        with pytest.raises(TypeError):
            BaseAnalyzer([])

    def test_17_status_terbanyak(self, sampel_data):
        analyzer = StatusGiziAnalyzer(sampel_data)
        terbanyak = analyzer.status_terbanyak()
        assert isinstance(terbanyak, str)
        assert len(terbanyak) > 0

    def test_18_data_kosong_tidak_error(self):
        analyzer = GenderAnalyzer([])
        assert analyzer.get_stunting_rate() == 0.0
        assert isinstance(analyzer.analyze(), dict)


# ════════════════════════════════════════════════════════════════
# TEST 19-20: service.py
# ════════════════════════════════════════════════════════════════

class TestService:

    def test_19_overall_stats_valid(self, service):
        stats = service.overall_stats()
        for key in ["total", "stunting", "severely_stunting", "normal", "stunting_rate"]:
            assert key in stats
        assert stats["stunting"] + stats["normal"] == stats["total"]

    def test_20_full_report_lengkap(self, service):
        report = service.full_report()
        for section in ["overall", "gender", "umur", "status", "insight"]:
            assert section in report
        assert isinstance(report["insight"], list)
        assert len(report["insight"]) > 0


# ════════════════════════════════════════════════════════════════
# TEST 21-31: patterns.py
# ════════════════════════════════════════════════════════════════

from patterns import (
    AppLogger, AnalyzerFactory,
    StuntingSubject, StatistikObserver, setup_event_system,
)


class TestSingletonPattern:

    def test_21_logger_singleton_instance_sama(self):
        assert AppLogger() is AppLogger() is AppLogger()

    def test_22_logger_log_tercatat(self):
        logger  = AppLogger()
        sebelum = logger.get_log_count()
        logger.info("Test log dari unit test")
        assert logger.get_log_count() == sebelum + 1

    def test_23_logger_berbeda_variabel_tetap_satu_data(self):
        log_a   = AppLogger()
        log_b   = AppLogger()
        sebelum = log_a.get_log_count()
        log_b.info("Ditulis lewat log_b")
        assert log_a.get_log_count() == sebelum + 1


class TestObserverPattern:

    def test_24_observer_menerima_event(self):
        received = []
        class Dummy(StatistikObserver):
            def update(self, event): received.append(event)
        subject = StuntingSubject()
        subject.subscribe(Dummy())
        subject.notify({"tipe": "test"})
        assert len(received) == 1

    def test_25_unsubscribe_tidak_terima_event(self):
        received = []
        class Dummy(StatistikObserver):
            def update(self, event): received.append(event)
        subject = StuntingSubject()
        obs = Dummy()
        subject.subscribe(obs)
        subject.unsubscribe(obs)
        subject.notify({"tipe": "test"})
        assert len(received) == 0

    def test_26_statistik_observer_hitung_event(self):
        subject   = StuntingSubject()
        statistik = StatistikObserver()
        subject.subscribe(statistik)
        subject.notify({"tipe": "data_dimuat",     "jumlah": 500})
        subject.notify({"tipe": "analisis_selesai","nama": "A", "stunting_rate": 55.0})
        subject.notify({"tipe": "analisis_selesai","nama": "B", "stunting_rate": 60.0})
        subject.notify({"tipe": "grafik_dibuat",   "path": "x.png"})
        s = statistik.get_statistik()
        assert s["total_data"] == 500
        assert s["total_analisis"] == 2
        assert s["total_grafik"] == 1


class TestFactoryPattern:

    def test_27_factory_buat_gender_analyzer(self, sampel_data):
        assert isinstance(AnalyzerFactory.create("gender", sampel_data), GenderAnalyzer)

    def test_28_factory_buat_age_analyzer(self, sampel_data):
        assert isinstance(AnalyzerFactory.create("umur", sampel_data), AgeAnalyzer)

    def test_29_factory_buat_status_analyzer(self, sampel_data):
        assert isinstance(AnalyzerFactory.create("status", sampel_data), StatusGiziAnalyzer)

    def test_30_factory_tipe_tidak_dikenal_raise_error(self, sampel_data):
        with pytest.raises(ValueError):
            AnalyzerFactory.create("tidak_ada_ini", sampel_data)

    def test_31_factory_hasil_analyze_valid(self, sampel_data):
        for tipe in ["gender", "umur", "status"]:
            hasil = AnalyzerFactory.create(tipe, sampel_data).analyze()
            assert isinstance(hasil, dict)
