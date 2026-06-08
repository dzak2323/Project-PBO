"""
service.py - Service Layer
Proyek PBO: Analisis Stunting Balita Indonesia
"""

import os
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

from repository import BalitaRepository
from analyzer   import GenderAnalyzer, AgeAnalyzer, StatusGiziAnalyzer
from patterns   import AppLogger, AnalyzerFactory, StuntingEventBus


class StuntingService:

    def __init__(self, repository: BalitaRepository,
                 event_bus: StuntingEventBus | None = None):
        self._repo   = repository
        self._logger = AppLogger()
        self._bus    = event_bus
        data         = self._repo.get_all()

        self._gender_analyzer = AnalyzerFactory.create("gender",  data)
        self._age_analyzer    = AnalyzerFactory.create("umur",    data)
        self._status_analyzer = AnalyzerFactory.create("status",  data)

        self._logger.info(f"StuntingService siap — {len(data):,} data, 3 analyzer via AnalyzerFactory.")
        self._publish({"tipe": "data_dimuat", "jumlah": len(data),
                       "file": self._repo.get_info().get("file", "")})

    def _publish(self, event: dict) -> None:
        if self._bus:
            self._bus.notify(event)

    # ── ANALISIS ────────────────────────────────────────────────

    def overall_stats(self) -> dict:
        data = self._repo.get_all()
        if not data:
            return {}
        stunting = sum(1 for b in data if b.is_stunting())
        severe   = sum(1 for b in data if b.is_severely_stunting())
        return {
            "total"             : len(data),
            "stunting"          : stunting,
            "severely_stunting" : severe,
            "normal"            : len(data) - stunting,
            "stunting_rate"     : round(stunting / len(data) * 100, 2),
            "severe_rate"       : round(severe   / len(data) * 100, 2),
        }

    def analisis_gender(self) -> dict:
        hasil = self._gender_analyzer.analyze()
        self._publish({"tipe": "analisis_selesai", "nama": "Gender",
                       "stunting_rate": self._gender_analyzer.get_stunting_rate() * 100})
        return hasil

    def analisis_umur(self) -> dict:
        hasil = self._age_analyzer.analyze()
        self._publish({"tipe": "analisis_selesai", "nama": "Kelompok Umur",
                       "stunting_rate": self._age_analyzer.get_stunting_rate() * 100})
        return hasil

    def analisis_status(self) -> dict:
        hasil = self._status_analyzer.analyze()
        self._publish({"tipe": "analisis_selesai", "nama": "Status Gizi",
                       "stunting_rate": self._status_analyzer.get_stunting_rate() * 100})
        return hasil

    def analisis_by_tipe(self, tipe: str) -> dict:
        data     = self._repo.get_all()
        analyzer = AnalyzerFactory.create(tipe, data)
        hasil    = analyzer.analyze()
        self._publish({"tipe": "analisis_selesai", "nama": tipe.title(),
                       "stunting_rate": analyzer.get_stunting_rate() * 100})
        return hasil

    def full_report(self) -> dict:
        return {
            "info_dataset" : self._repo.get_info(),
            "overall"      : self.overall_stats(),
            "insight"      : self._generate_insights(),
            # "gender"       : self.analisis_gender(),
            # "umur"         : self.analisis_umur(),
            # "status"       : self.analisis_status(),
        }

    def _generate_insights(self) -> list[str]:
        insights = []
        overall  = self.overall_stats()
        if not overall:
            return insights

        insights.append(
            f"Dari {overall['total']:,} balita, {overall['stunting_rate']}% mengalami stunting "
            f"({overall['stunting']:,} anak)."
        )

        gender_hasil = self._gender_analyzer.analyze()
        lk = gender_hasil.get("laki-laki", {}).get("stunting_rate", 0)
        pr = gender_hasil.get("perempuan", {}).get("stunting_rate", 0)
        lebih_rentan = self._gender_analyzer.gender_lebih_rentan()
        insights.append(
            f"Laki-laki ({lk}%) vs Perempuan ({pr}%). "
            f"Gender paling rentan: {lebih_rentan.title()}."
        )

        paling_rentan = self._age_analyzer.kelompok_paling_rentan()
        umur_hasil    = self._age_analyzer.analyze()
        umur_rate     = umur_hasil.get(paling_rentan, {}).get("stunting_rate", 0)
        insights.append(
            f"Kelompok umur paling rentan: {paling_rentan} (stunting rate {umur_rate}%)."
        )

        status_hasil  = self._status_analyzer.analyze()
        terbanyak     = self._status_analyzer.status_terbanyak()
        jml           = status_hasil["distribusi"][terbanyak]["jumlah"]
        pct           = status_hasil["distribusi"][terbanyak]["persentase"]
        insights.append(
            f"Status gizi terbanyak: '{terbanyak}' ({jml:,} balita / {pct}%)."
        )

        return insights

    # ── VISUALISASI ─────────────────────────────────────────────

    def buat_semua_grafik(self, output_dir: str = "output_grafik") -> list[str]:
        os.makedirs(output_dir, exist_ok=True)
        files = [
            self._grafik_bar_gender(output_dir),
            self._grafik_bar_umur(output_dir),
            self._grafik_distribusi_status(output_dir),
            self._grafik_tb_per_status(output_dir),
        ]
        for f in files:
            self._publish({"tipe": "grafik_dibuat", "path": f})
        return files

    def _style_ax(self, ax, title, xlabel, ylabel):
        ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
        ax.set_xlabel(xlabel, fontsize=10)
        ax.set_ylabel(ylabel, fontsize=10)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.yaxis.grid(True, linestyle="--", alpha=0.5)
        ax.set_axisbelow(True)

    def _grafik_bar_gender(self, output_dir):
        d      = self._gender_analyzer.analyze()
        labels = list(d.keys())
        rates  = [d[g]["stunting_rate"] for g in labels]
        colors = ["#0F3460", "#1D9E75"]
        fig, ax = plt.subplots(figsize=(7, 4))
        bars = ax.bar(labels, rates, color=colors, width=0.5, edgecolor="white")
        for bar, rate in zip(bars, rates):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                    f"{rate}%", ha="center", va="bottom", fontsize=11, fontweight="bold")
        ax.set_ylim(0, max(rates) * 1.2)
        self._style_ax(ax, "Stunting Rate berdasarkan Jenis Kelamin", "Jenis Kelamin", "Stunting Rate (%)")
        plt.tight_layout()
        path = os.path.join(output_dir, "1_bar_gender.png")
        plt.savefig(path, dpi=150, bbox_inches="tight"); plt.close()
        return path

    def _grafik_bar_umur(self, output_dir):
        d      = self._age_analyzer.analyze()
        labels = list(d.keys())
        rates  = [d[k]["stunting_rate"] for k in labels]
        colors = ["#0F3460", "#185FA5", "#1D9E75", "#0F6E56", "#BA7517"][:len(labels)]
        fig, ax = plt.subplots(figsize=(9, 4))
        bars = ax.bar(labels, rates, color=colors, width=0.6, edgecolor="white")
        for bar, rate in zip(bars, rates):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                    f"{rate}%", ha="center", va="bottom", fontsize=9.5, fontweight="bold")
        ax.set_ylim(0, max(rates) * 1.2)
        self._style_ax(ax, "Stunting Rate berdasarkan Kelompok Umur", "Kelompok Umur", "Stunting Rate (%)")
        plt.xticks(fontsize=9); plt.tight_layout()
        path = os.path.join(output_dir, "2_bar_umur.png")
        plt.savefig(path, dpi=150, bbox_inches="tight"); plt.close()
        return path

    def _grafik_distribusi_status(self, output_dir):
        d      = self._status_analyzer.analyze()["distribusi"]
        warna  = {"severely stunted": "#D85A30", "stunted": "#BA7517",
                  "normal": "#1D9E75", "tinggi": "#0F3460"}
        labels = [k for k, v in d.items() if v["jumlah"] > 0]
        sizes  = [d[k]["jumlah"] for k in labels]
        colors = [warna[k] for k in labels]
        fig, ax = plt.subplots(figsize=(7, 4))
        _, _, autotexts = ax.pie(sizes, labels=None, colors=colors, autopct="%1.1f%%",
                                 startangle=140, pctdistance=0.75,
                                 wedgeprops={"edgecolor": "white", "linewidth": 1.5})
        for at in autotexts:
            at.set_fontsize(9); at.set_fontweight("bold")
        patches = [mpatches.Patch(color=colors[i], label=f"{labels[i].title()} ({sizes[i]:,})")
                   for i in range(len(labels))]
        ax.legend(handles=patches, loc="lower right", fontsize=9)
        ax.set_title("Distribusi Status Gizi Balita", fontsize=13, fontweight="bold", pad=12)
        plt.tight_layout()
        path = os.path.join(output_dir, "3_pie_status.png")
        plt.savefig(path, dpi=150, bbox_inches="tight"); plt.close()
        return path

    def _grafik_tb_per_status(self, output_dir):
        """Grafik rata-rata tinggi badan per status gizi."""
        semua_status = ["severely stunted", "stunted", "normal", "tinggi"]
        warna        = {"severely stunted": "#D85A30", "stunted": "#BA7517",
                        "normal": "#1D9E75", "tinggi": "#0F3460"}
        data  = self._repo.get_all()
        labels, means, colors = [], [], []
        for status in semua_status:
            group = [b.tinggi_badan for b in data if b.status_gizi.lower() == status]
            if group:
                labels.append(status.title())
                means.append(round(sum(group) / len(group), 1))
                colors.append(warna[status])
        fig, ax = plt.subplots(figsize=(8, 4))
        bars = ax.bar(labels, means, color=colors, width=0.55, edgecolor="white")
        for bar, val in zip(bars, means):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                    f"{val} cm", ha="center", va="bottom", fontsize=10, fontweight="bold")
        ax.set_ylim(0, max(means) * 1.15)
        self._style_ax(ax, "Rata-rata Tinggi Badan per Status Gizi",
                       "Status Gizi", "Rata-rata Tinggi Badan (cm)")
        plt.tight_layout()
        path = os.path.join(output_dir, "4_bar_tb_status.png")
        plt.savefig(path, dpi=150, bbox_inches="tight"); plt.close()
        return path

    def export_json(self, output_path: str = "laporan_stunting.json") -> str:
        report = self.full_report()
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        self._logger.info(f"Laporan diekspor ke: {output_path}")
        return output_path
