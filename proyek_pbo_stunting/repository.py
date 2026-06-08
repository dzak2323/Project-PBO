"""
repository.py - Repository Pattern untuk akses data balita
Proyek PBO: Analisis Stunting Balita Indonesia
"""

import csv
from model import Balita


class BalitaRepository:
    """
    Mengelola akses dan penyimpanan data balita dari file CSV.
    Dataset memiliki 4 kolom: Umur, Jenis Kelamin, Tinggi Badan, Status Gizi.
    """

    def __init__(self):
        self._data      : list[Balita] = []
        self._file_path : str = ""
        self._skipped   : int = 0

    def load_csv(self, file_path: str) -> int:
        self._file_path = file_path
        self._data.clear()
        self._skipped = 0

        with open(file_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for i, row in enumerate(reader):
                try:
                    row = {k.strip(): v.strip() for k, v in row.items()}

                    # Normalisasi gender
                    gender_raw = row.get("Jenis Kelamin", row.get("jenis_kelamin", "")).lower()
                    if gender_raw in ("l", "laki", "male", "m"):
                        gender_raw = "laki-laki"
                    elif gender_raw in ("p", "female", "f", "wanita"):
                        gender_raw = "perempuan"

                    balita = Balita(
                        id            = i + 1,
                        umur          = int(float(row.get("Umur (bulan)", row.get("umur", 0)))),
                        jenis_kelamin = gender_raw,
                        tinggi_badan  = float(row.get("Tinggi Badan (cm)", row.get("tinggi_badan", 0))),
                        status_gizi   = row.get("Status Gizi", row.get("status_gizi", "")).lower(),
                    )
                    self._data.append(balita)
                except (ValueError, KeyError, TypeError):
                    self._skipped += 1

        return len(self._data)

    def get_all(self) -> list[Balita]:
        return list(self._data)

    def get_stunting(self) -> list[Balita]:
        return [b for b in self._data if b.is_stunting()]

    def get_severely_stunting(self) -> list[Balita]:
        return [b for b in self._data if b.is_severely_stunting()]

    def get_normal(self) -> list[Balita]:
        return [b for b in self._data if not b.is_stunting()]

    def filter_by_gender(self, gender: str) -> list[Balita]:
        return [b for b in self._data if b.jenis_kelamin == gender.lower()]

    def filter_by_kelompok_umur(self, kelompok: str) -> list[Balita]:
        return [b for b in self._data if b.kelompok_umur() == kelompok]

    def filter_by(self, **kwargs) -> list[Balita]:
        result = list(self._data)
        for key, val in kwargs.items():
            result = [b for b in result if getattr(b, key, None) == val]
        return result

    def count(self) -> int:
        return len(self._data)

    def get_info(self) -> dict:
        return {
            "file"              : self._file_path,
            "total_data"        : len(self._data),
            "skipped"           : self._skipped,
            "stunting"          : len(self.get_stunting()),
            "severely_stunting" : len(self.get_severely_stunting()),
        }

    def __len__(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return f"BalitaRepository(n={len(self._data)}, file='{self._file_path}')"
