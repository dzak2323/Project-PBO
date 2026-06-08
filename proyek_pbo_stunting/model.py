"""
model.py - Model data entitas Balita
Proyek PBO: Analisis Stunting Balita Indonesia
"""

from dataclasses import dataclass


@dataclass
class Balita:
    """
    Representasi data satu balita dari dataset stunting.
    Menerapkan konsep Enkapsulasi dan @dataclass (Materi 13).

    Dataset memiliki 4 kolom:
    - Umur (bulan), Jenis Kelamin, Tinggi Badan (cm), Status Gizi
    """
    id            : int
    umur          : int     # dalam bulan (0-60)
    jenis_kelamin : str     # 'laki-laki' atau 'perempuan'
    tinggi_badan  : float   # dalam cm
    status_gizi   : str     # 'severely stunted', 'stunted', 'normal', 'tinggi'

    def __post_init__(self):
        """Validasi data saat objek dibuat — prinsip fail-fast."""
        if self.umur < 0 or self.umur > 60:
            raise ValueError(f"Umur harus antara 0-60 bulan, dapat: {self.umur}")
        if self.tinggi_badan <= 0 or self.tinggi_badan > 150:
            raise ValueError(f"Tinggi badan tidak valid: {self.tinggi_badan}")
        if self.jenis_kelamin.lower() not in ("laki-laki", "perempuan"):
            raise ValueError(f"Jenis kelamin tidak valid: {self.jenis_kelamin}")

    def is_stunting(self) -> bool:
        """Cek apakah balita mengalami stunting (termasuk severely stunted)."""
        status = self.status_gizi.lower().strip()
        return status in ("stunting", "stunted", "severely stunting", "severely stunted")

    def is_severely_stunting(self) -> bool:
        """Cek apakah balita mengalami stunting parah."""
        status = self.status_gizi.lower().strip()
        return status in ("severely stunting", "severely stunted")

    def is_laki_laki(self) -> bool:
        return self.jenis_kelamin.lower() == "laki-laki"

    def kelompok_umur(self) -> str:
        """Kategorikan balita berdasarkan kelompok umur."""
        if self.umur <= 12:
            return "0-12 bulan"
        elif self.umur <= 24:
            return "13-24 bulan"
        elif self.umur <= 36:
            return "25-36 bulan"
        elif self.umur <= 48:
            return "37-48 bulan"
        else:
            return "49-60 bulan"

    def __str__(self) -> str:
        return (
            f"Balita(id={self.id}, "
            f"umur={self.umur}bln, "
            f"gender={self.jenis_kelamin}, "
            f"TB={self.tinggi_badan}cm, "
            f"status={self.status_gizi})"
        )
