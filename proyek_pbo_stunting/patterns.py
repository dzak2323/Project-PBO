"""
patterns.py - Implementasi Design Patterns
Proyek PBO: Analisis Stunting Balita Indonesia

Berisi 3 design pattern dari Materi 12:
1. Singleton Pattern  → AppLogger
2. Observer Pattern   → StuntingEventSystem
3. Factory Pattern    → AnalyzerFactory
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import datetime


# ════════════════════════════════════════════════════════════════
# 1. SINGLETON PATTERN — AppLogger
#    Problem : Logger dibuat berkali-kali = log berulang & boros
#    Solution: Satu instance logger untuk seluruh aplikasi
# ════════════════════════════════════════════════════════════════

class AppLogger:
    """
    Singleton logger untuk seluruh aplikasi.

    Memastikan hanya ADA SATU instance logger yang aktif,
    sehingga semua log terpusat dan tidak ada duplikasi.

    Pattern: Singleton (Creational Pattern)
    Implementasi: __new__ untuk kontrol instantiation
    """

    _instance: AppLogger | None = None
    _log_entries: list[str] = []

    def __new__(cls) -> AppLogger:
        """
        __new__ dipanggil sebelum __init__.
        Hanya buat instance PERTAMA KALI saja — setelah itu
        selalu kembalikan instance yang sudah ada.
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            print("[Logger] Instance AppLogger dibuat (Singleton).")
        return cls._instance

    def log(self, level: str, message: str) -> None:
        """Catat log dengan timestamp dan level."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = f"[{timestamp}] [{level.upper()}] {message}"
        self._log_entries.append(entry)
        print(entry)

    def info(self, message: str) -> None:
        self.log("INFO", message)

    def warning(self, message: str) -> None:
        self.log("WARN", message)

    def error(self, message: str) -> None:
        self.log("ERROR", message)

    def get_all_logs(self) -> list[str]:
        """Kembalikan semua entri log."""
        return list(self._log_entries)

    def get_log_count(self) -> int:
        return len(self._log_entries)


# ════════════════════════════════════════════════════════════════
# 2. OBSERVER PATTERN — StuntingEventSystem
#    Problem : Banyak komponen perlu tahu saat data dimuat/
#              analisis selesai, tapi tidak boleh tight-coupled
#    Solution: Event system — subscriber daftar, publisher kirim
# ════════════════════════════════════════════════════════════════

class StuntingObserver(ABC):
    """
    Base class (Abstract) untuk semua observer.
    Setiap observer WAJIB implementasi method update().

    Pattern: Observer (Behavioral Pattern)
    """

    @abstractmethod
    def update(self, event: dict) -> None:
        """Terima dan proses event dari subject."""
        ...

    def __repr__(self) -> str:
        return self.__class__.__name__


class StuntingSubject:
    """
    Subject (Publisher) dalam Observer Pattern.
    Menyimpan daftar observer dan mengirim notifikasi event.
    """

    def __init__(self):
        self._observers: list[StuntingObserver] = []

    def subscribe(self, observer: StuntingObserver) -> None:
        """Daftarkan observer agar menerima event."""
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer: StuntingObserver) -> None:
        """Hapus observer dari daftar."""
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: dict) -> None:
        """
        Kirim event ke SEMUA observer yang terdaftar.
        Subject tidak perlu tahu siapa observernya — loosely coupled.
        """
        for observer in self._observers:
            observer.update(event)

    def observer_count(self) -> int:
        return len(self._observers)


# ── Implementasi Observer konkret ────────────────────────────────

class LogObserver(StuntingObserver):
    """
    Observer yang mencatat semua event ke AppLogger (Singleton).
    Contoh: kombinasi Observer + Singleton pattern.
    """

    def __init__(self):
        self._logger = AppLogger()  # Singleton — pasti instance yang sama

    def update(self, event: dict) -> None:
        tipe = event.get("tipe", "unknown")
        if tipe == "data_dimuat":
            self._logger.info(
                f"Dataset berhasil dimuat: {event.get('jumlah', 0):,} baris "
                f"dari '{event.get('file', '')}'"
            )
        elif tipe == "analisis_selesai":
            self._logger.info(
                f"Analisis '{event.get('nama', '')}' selesai — "
                f"stunting rate: {event.get('stunting_rate', 0):.1f}%"
            )
        elif tipe == "grafik_dibuat":
            self._logger.info(f"Grafik disimpan: {event.get('path', '')}")
        elif tipe == "error":
            self._logger.error(f"Error: {event.get('pesan', '')}")
        else:
            self._logger.info(f"Event: {tipe} — {event}")


class StatistikObserver(StuntingObserver):
    """
    Observer yang mengumpulkan statistik penggunaan program.
    Contoh: berapa kali analisis dijalankan, total data diproses.
    """

    def __init__(self):
        self._total_analisis    : int = 0
        self._total_data        : int = 0
        self._total_grafik      : int = 0

    def update(self, event: dict) -> None:
        tipe = event.get("tipe", "")
        if tipe == "data_dimuat":
            self._total_data += event.get("jumlah", 0)
        elif tipe == "analisis_selesai":
            self._total_analisis += 1
        elif tipe == "grafik_dibuat":
            self._total_grafik += 1

    def get_statistik(self) -> dict:
        return {
            "total_analisis" : self._total_analisis,
            "total_data"     : self._total_data,
            "total_grafik"   : self._total_grafik,
        }

    def tampilkan(self) -> None:
        s = self.get_statistik()
        print(f"\n  [StatistikObserver]")
        print(f"  Total analisis dijalankan : {s['total_analisis']}")
        print(f"  Total data diproses       : {s['total_data']:,}")
        print(f"  Total grafik dibuat       : {s['total_grafik']}")


class PeringatanStuntingObserver(StuntingObserver):
    """
    Observer yang memberi peringatan jika stunting rate
    melebihi ambang batas tertentu (default: 50%).
    """

    def __init__(self, ambang_batas: float = 50.0):
        self._ambang = ambang_batas
        self._logger = AppLogger()

    def update(self, event: dict) -> None:
        if event.get("tipe") == "analisis_selesai":
            rate = event.get("stunting_rate", 0)
            if rate >= self._ambang:
                self._logger.warning(
                    f"PERINGATAN: Stunting rate {rate:.1f}% melebihi "
                    f"ambang batas {self._ambang}% pada analisis "
                    f"'{event.get('nama', '')}'"
                )


# ════════════════════════════════════════════════════════════════
# 3. FACTORY PATTERN — AnalyzerFactory
#    Problem : Kode pemanggil harus tahu class analyzer mana yang
#              harus dipakai (GenderAnalyzer, AgeAnalyzer, dll)
#    Solution: Factory memilih dan membuat analyzer yang tepat
#              berdasarkan string tipe — decoupled dari detail class
# ════════════════════════════════════════════════════════════════

class AnalyzerFactory:
    """
    Factory untuk membuat Analyzer yang sesuai berdasarkan tipe.

    Pattern: Factory (Creational Pattern)
    Keuntungan:
    - Pemanggil tidak perlu import semua class analyzer
    - Mudah tambah analyzer baru tanpa ubah kode pemanggil
    - Centralized creation logic — satu tempat untuk maintenance

    Contoh penggunaan:
        analyzer = AnalyzerFactory.create("gender", data)
        hasil = analyzer.analyze()
    """

    # Registry tipe analyzer yang tersedia
    _registry: dict[str, type] = {}

    @classmethod
    def register(cls, tipe: str, analyzer_class: type) -> None:
        """
        Daftarkan analyzer baru ke factory.
        Memungkinkan extensibility tanpa ubah Factory (OCP - SOLID).
        """
        cls._registry[tipe.lower()] = analyzer_class

    @classmethod
    def create(cls, tipe: str, data: list) -> object:
        """
        Buat dan kembalikan instance analyzer berdasarkan tipe.

        Args:
            tipe : "gender", "umur", "nutrisi"
            data : list[Balita] untuk dianalisis

        Returns:
            Instance analyzer yang sesuai

        Raises:
            ValueError jika tipe tidak dikenal
        """
        # Lazy import — hindari circular import
        from analyzer import GenderAnalyzer, AgeAnalyzer, StatusGiziAnalyzer

        # Isi registry saat pertama kali create dipanggil
        if not cls._registry:
            cls._registry = {
                "gender" : GenderAnalyzer,
                "umur"   : AgeAnalyzer,
                "status" : StatusGiziAnalyzer,
            }

        tipe_lower = tipe.lower()
        if tipe_lower not in cls._registry:
            tersedia = list(cls._registry.keys())
            raise ValueError(
                f"Tipe analyzer '{tipe}' tidak dikenal. "
                f"Tersedia: {tersedia}"
            )

        analyzer_class = cls._registry[tipe_lower]
        return analyzer_class(data)

    @classmethod
    def tipe_tersedia(cls) -> list[str]:
        """Daftar tipe analyzer yang bisa dibuat."""
        from analyzer import GenderAnalyzer, AgeAnalyzer, StatusGiziAnalyzer
        if not cls._registry:
            cls._registry = {
                "gender"  : GenderAnalyzer,
                "umur"    : AgeAnalyzer,
                "nutrisi" : NutritionAnalyzer,
                "age"     : AgeAnalyzer,
                "gizi"    : NutritionAnalyzer,
            }
        return sorted(set(cls._registry.keys()))


# ════════════════════════════════════════════════════════════════
# EVENT BUS — penghubung semua pattern
# Subject global yang bisa dipakai di seluruh aplikasi
# ════════════════════════════════════════════════════════════════

class StuntingEventBus(StuntingSubject):
    """
    Event bus global — kombinasi Observer + Singleton.
    Semua komponen aplikasi bisa publish/subscribe event lewat sini.
    """
    _instance: StuntingEventBus | None = None

    def __new__(cls) -> StuntingEventBus:
        if cls._instance is None:
            cls._instance = super(StuntingSubject, cls).__new__(cls)
            cls._instance._observers = []
        return cls._instance

    @classmethod
    def get_instance(cls) -> StuntingEventBus:
        return cls()


def setup_event_system() -> tuple[StuntingEventBus, StatistikObserver]:
    """
    Inisialisasi event system dengan semua observer terdaftar.
    Dipanggil sekali saat aplikasi start.

    Returns:
        (event_bus, statistik_observer) — untuk dipakai di main
    """
    bus = StuntingEventBus.get_instance()

    log_obs      = LogObserver()
    statistik    = StatistikObserver()
    peringatan   = PeringatanStuntingObserver(ambang_batas=50.0)

    bus.subscribe(log_obs)
    bus.subscribe(statistik)
    bus.subscribe(peringatan)

    return bus, statistik
