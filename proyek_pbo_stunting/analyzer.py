"""
analyzer.py - Abstract Base Class dan subclass analyzer
Proyek PBO: Analisis Stunting Balita Indonesia
"""

from abc import ABC, abstractmethod
from model import Balita


class BaseAnalyzer(ABC):
    """
    Abstract base class untuk semua analyzer.
    Subclass WAJIB implementasi method analyze().
    """

    def __init__(self, data: list[Balita], name: str = ""):
        self._data : list[Balita] = data
        self._name : str = name or self.__class__.__name__

    @abstractmethod
    def analyze(self) -> dict: ...

    def get_stunting_rate(self) -> float:
        if not self._data:
            return 0.0
        stunting = sum(1 for b in self._data if b.is_stunting())
        return stunting / len(self._data)

    def get_severely_stunting_rate(self) -> float:
        if not self._data:
            return 0.0
        severe = sum(1 for b in self._data if b.is_severely_stunting())
        return severe / len(self._data)

    def get_summary(self) -> dict:
        return {
            "analyzer"               : self._name,
            "total_data"             : len(self._data),
            "stunting_rate"          : round(self.get_stunting_rate() * 100, 2),
            "severely_stunting_rate" : round(self.get_severely_stunting_rate() * 100, 2),
        }

    def __repr__(self) -> str:
        return f"{self._name}(n={len(self._data)})"


# ── SUBCLASS 1: Gender ───────────────────────────────────────────

class GenderAnalyzer(BaseAnalyzer):
    """Analisis stunting berdasarkan jenis kelamin."""

    def __init__(self, data: list[Balita]):
        super().__init__(data, "GenderAnalyzer")

    def analyze(self) -> dict:
        result = {}
        for gender in ["laki-laki", "perempuan"]:
            group = [b for b in self._data if b.jenis_kelamin == gender]
            if not group:
                continue
            stunting = sum(1 for b in group if b.is_stunting())
            severe   = sum(1 for b in group if b.is_severely_stunting())
            result[gender] = {
                "total"             : len(group),
                "stunting"          : stunting,
                "severely_stunting" : severe,
                "normal"            : len(group) - stunting,
                "stunting_rate"     : round(stunting / len(group) * 100, 2),
                "severe_rate"       : round(severe   / len(group) * 100, 2),
            }
        return result

    def gender_lebih_rentan(self) -> str:
        hasil = self.analyze()
        if not hasil:
            return "data kosong"
        return max(hasil, key=lambda g: hasil[g]["stunting_rate"])


# ── SUBCLASS 2: Age ──────────────────────────────────────────────

class AgeAnalyzer(BaseAnalyzer):
    """Analisis stunting berdasarkan kelompok umur."""

    KELOMPOK_URUTAN = [
        "0-12 bulan", "13-24 bulan", "25-36 bulan",
        "37-48 bulan", "49-60 bulan",
    ]

    def __init__(self, data: list[Balita]):
        super().__init__(data, "AgeAnalyzer")

    def analyze(self) -> dict:
        result = {}
        for kelompok in self.KELOMPOK_URUTAN:
            group = [b for b in self._data if b.kelompok_umur() == kelompok]
            if not group:
                continue
            stunting  = sum(1 for b in group if b.is_stunting())
            tb_values = [b.tinggi_badan for b in group]
            result[kelompok] = {
                "total"         : len(group),
                "stunting"      : stunting,
                "stunting_rate" : round(stunting / len(group) * 100, 2),
                "rata_tb"       : round(sum(tb_values) / len(tb_values), 2),
            }
        return result

    def kelompok_paling_rentan(self) -> str:
        hasil = self.analyze()
        if not hasil:
            return "data kosong"
        return max(hasil, key=lambda k: hasil[k]["stunting_rate"])

    def rata_rata_umur(self) -> float:
        if not self._data:
            return 0.0
        return round(sum(b.umur for b in self._data) / len(self._data), 1)


# ── SUBCLASS 3: Status Gizi ──────────────────────────────────────

class StatusGiziAnalyzer(BaseAnalyzer):
    """
    Analisis distribusi status gizi dan tinggi badan.
    Menggantikan NutritionAnalyzer — disesuaikan dengan dataset
    yang tidak memiliki kolom ASI eksklusif dan berat badan.
    """

    def __init__(self, data: list[Balita]):
        super().__init__(data, "StatusGiziAnalyzer")

    def analyze(self) -> dict:
        # ── Distribusi status gizi ────────────────────
        semua_status = ["severely stunted", "stunted", "normal", "tinggi"]
        distribusi = {}
        for status in semua_status:
            count = sum(1 for b in self._data if b.status_gizi.lower() == status)
            distribusi[status] = {
                "jumlah"     : count,
                "persentase" : round(count / len(self._data) * 100, 2) if self._data else 0,
            }

        # ── Statistik tinggi badan ────────────────────
        tb_list = [b.tinggi_badan for b in self._data]

        # ── Stunting rate per gender ──────────────────
        stunting_per_gender = {}
        for gender in ["laki-laki", "perempuan"]:
            group    = [b for b in self._data if b.jenis_kelamin == gender]
            stunting = sum(1 for b in group if b.is_stunting())
            stunting_per_gender[gender] = {
                "total"         : len(group),
                "stunting"      : stunting,
                "stunting_rate" : round(stunting / len(group) * 100, 2) if group else 0,
            }

        return {
            "distribusi"          : distribusi,
            "rata_tb"             : round(sum(tb_list) / len(tb_list), 2) if tb_list else 0,
            "min_tb"              : min(tb_list) if tb_list else 0,
            "max_tb"              : max(tb_list) if tb_list else 0,
            "stunting_per_gender" : stunting_per_gender,
        }

    def status_terbanyak(self) -> str:
        """Kembalikan status gizi dengan jumlah terbanyak."""
        hasil = self.analyze()
        dist  = hasil["distribusi"]
        return max(dist, key=lambda s: dist[s]["jumlah"])
