"""Pembuatan visualisasi artikel siap-cetak (300 DPI) dan pelaporan lingkungan eksekusi."""
from __future__ import annotations

import datetime as dt
import importlib.metadata
import os
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
import seaborn as sns
import sklearn
import joblib
from sklearn.metrics import average_precision_score, confusion_matrix, precision_recall_curve, roc_auc_score, roc_curve

from .config import EXPECTED_LF_SHA256, FIGURES_DIR, PROJECT_ROOT, SEED, TARGET_COL


def detect_cpu_name() -> str:
    """Mendeteksi nama CPU perangkat tempat kode dijalankan."""
    cpu_nama = platform.processor() or "Tidak terdeteksi"
    if platform.system() == "Windows":
        try:
            out = subprocess.check_output(
                ["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor | Select-Object -First 1).Name"],
                text=True,
                timeout=5,
            ).strip()
            if out:
                cpu_nama = out
        except (OSError, subprocess.SubprocessError):
            pass
    return cpu_nama


def _optional_pkg_version(pkg_name: str) -> str:
    """Mengembalikan versi paket opsional jika terpasang, tanpa memaksa dependensi runtime."""
    try:
        return importlib.metadata.version(pkg_name)
    except importlib.metadata.PackageNotFoundError:
        return "not installed"


def collect_environment_info(output_path: Path | None = None, experiment_note: str = "") -> Path:
    """Mencatat spesifikasi perangkat, versi Python/pustaka, seed, dan hash dataset ke environment_info.txt."""
    target = output_path or (PROJECT_ROOT / "environment_info.txt")
    lines = [
        "=== INFORMASI LINGKUNGAN REPRODUCIBILITY P14 ===",
        f"Timestamp Eksekusi : {dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"OS & Arsitektur    : {platform.system()} {platform.release()} ({platform.machine()})",
        f"Platform Lengkap   : {platform.platform()}",
        f"Prosesor (CPU)     : {detect_cpu_name()} ({os.cpu_count() or 1} logical cores)",
        f"Python             : {sys.version.split()[0]}",
        f"NumPy              : {np.__version__}",
        f"Pandas             : {pd.__version__}",
        f"Scikit-learn       : {sklearn.__version__}",
        f"SciPy              : {scipy.__version__}",
        f"Matplotlib         : {matplotlib.__version__}",
        f"Seaborn            : {sns.__version__}",
        f"Joblib             : {joblib.__version__}",
        f"nbformat           : {_optional_pkg_version('nbformat')}",
        f"nbclient           : {_optional_pkg_version('nbclient')}",
        f"Global SEED        : {SEED}",
        f"Dataset LF SHA-256 : {EXPECTED_LF_SHA256}",
    ]
    if experiment_note:
        lines.append(f"Catatan Eksperimen : {experiment_note}")
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target


def plot_eda_overview(df: pd.DataFrame, save_path: Path | None = None) -> Path:
    """Gambar 1: Distribusi Target (3 kelas & biner) serta fitur kunci Semester 1."""
    out = save_path or (FIGURES_DIR / "01_eda_target_and_key_features.png")
    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.6), constrained_layout=True)

    # Panel A: Target asli 3 kelas
    ax0 = axes[0]
    counts3 = df[TARGET_COL].value_counts().reindex(["Graduate", "Dropout", "Enrolled"])
    colors3 = ["#1E8449", "#C0392B", "#D68910"]
    bars = ax0.bar(counts3.index, counts3.values, color=colors3, edgecolor="black", linewidth=0.6)
    for b, v in zip(bars, counts3.values):
        ax0.text(b.get_x() + b.get_width() / 2, v + 55, f"{v:,}\n({v/len(df)*100:.1f}%)", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    ax0.set_ylim(0, max(counts3.values) * 1.20)
    ax0.set_title("A. Distribusi Target Asli (3 Kelas)", fontweight="bold")
    ax0.set_xlabel("Kategori Target Asli")
    ax0.set_ylabel("Jumlah Mahasiswa (baris)")
    ax0.grid(True, axis="y", linestyle=":", alpha=0.5)

    # Panel B: SKS Lulus Semester 1 per Target
    ax1 = axes[1]
    order_cls = ["Dropout", "Enrolled", "Graduate"]
    sns.boxplot(
        data=df,
        x=TARGET_COL,
        y="Curricular units 1st sem (approved)",
        order=order_cls,
        hue=TARGET_COL,
        hue_order=order_cls,
        palette={"Dropout": "#C0392B", "Enrolled": "#D68910", "Graduate": "#1E8449"},
        legend=False,
        ax=ax1,
    )
    ax1.set_title("B. Mata Kuliah Lulus Sem. 1 per Kelas", fontweight="bold")
    ax1.set_xlabel("Target Asli (Dropout vs Enrolled vs Graduate)")
    ax1.set_ylabel("Curricular units 1st sem (approved)")
    ax1.grid(True, axis="y", linestyle=":", alpha=0.5)

    # Panel C: Rata-rata Nilai Semester 1 per Target
    ax2 = axes[2]
    sns.boxplot(
        data=df,
        x=TARGET_COL,
        y="Curricular units 1st sem (grade)",
        order=order_cls,
        hue=TARGET_COL,
        hue_order=order_cls,
        palette={"Dropout": "#C0392B", "Enrolled": "#D68910", "Graduate": "#1E8449"},
        legend=False,
        ax=ax2,
    )
    ax2.set_title("C. Nilai Rata-Rata Sem. 1 per Kelas", fontweight="bold")
    ax2.set_xlabel("Target Asli (Dropout vs Enrolled vs Graduate)")
    ax2.set_ylabel("Curricular units 1st sem (grade)")
    ax2.grid(True, axis="y", linestyle=":", alpha=0.5)

    fig.suptitle(
        f"Audit Target dan Sebaran Dua Fitur Akademik Kunci Semester Pertama (UCI #697, N = {len(df):,})",
        fontsize=11.0,
        fontweight="bold",
    )
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_cv_comparison(df_summary: pd.DataFrame, save_path: Path | None = None) -> Path:
    """Gambar 2: Perbandingan 6 model pada 5-Fold Stratified CV di Development Set (n=3.539)."""
    out = save_path or (FIGURES_DIR / "02_cv_model_comparison_ap_roc_brier.png")
    df_p = df_summary.copy()
    short_names = [
        n.replace("DummyClassifier (prior)", "Dummy (prior)")
         .replace("LogisticRegression (C=1.0, default)", "LogReg (C=1.0)")
         .replace("LogisticRegression (C=0.3, P12)", "LogReg (C=0.3)")
         .replace("DecisionTree (default)", "DT (default)")
         .replace("DecisionTree (tuned Nested-CV)", "DT (Nested-CV)")
         .replace("DecisionTree (tuned GridSearchCV)", "DT (tuned)")
         .replace("MLPClassifier ((32,) ReLU, ES)", "MLP (32, ReLU)")
        for n in df_p["model"]
    ]
    y_pos = np.arange(len(df_p))

    fig, axes = plt.subplots(1, 3, figsize=(15.4, 4.9), constrained_layout=True)

    # Panel A: Train AP vs Mean CV AP (±1 SD)
    ax0 = axes[0]
    for idx in range(len(df_p)):
        ax0.plot([df_p.loc[idx, "mean_cv_ap"], df_p.loc[idx, "mean_train_ap"]], [y_pos[idx], y_pos[idx]], color="#7F8C8D", linewidth=1.8, zorder=2)
    ax0.scatter(df_p["mean_train_ap"], y_pos, color="#E67E22", marker="D", s=68, zorder=4, label="Mean Train AP (5 fold)")
    ax0.errorbar(
        df_p["mean_cv_ap"],
        y_pos,
        xerr=df_p["sd_cv_ap"],
        fmt="o",
        color="#1F618D",
        ecolor="#1F618D",
        markersize=7,
        elinewidth=1.8,
        capsize=4,
        zorder=5,
        label="Mean CV AP (±1 SD)",
    )
    ax0.set_yticks(y_pos)
    ax0.set_yticklabels(short_names)
    ax0.invert_yaxis()
    ax0.set_xlim(0.25, 1.05)
    ax0.set_xlabel("Average Precision (AP) [0,25 s.d. 1,05]")
    ax0.set_title("A. Train AP vs 5-Fold CV AP (±1 SD)", fontweight="bold")
    ax0.grid(True, linestyle=":", alpha=0.5)
    ax0.legend(loc="lower left", fontsize=8.0, frameon=True)

    # Panel B: ROC-AUC & F1@0.50
    ax1 = axes[1]
    h = 0.36
    b1 = ax1.barh(y_pos - h / 2, df_p["mean_cv_roc_auc"], height=h, color="#2E86C1", edgecolor="black", linewidth=0.5, label="Mean CV ROC-AUC")
    b2 = ax1.barh(y_pos + h / 2, df_p["mean_cv_f1"], height=h, color="#16A085", edgecolor="black", linewidth=0.5, label="Mean CV F1 (@0,50)")
    for rect, val in list(zip(b1, df_p["mean_cv_roc_auc"])) + list(zip(b2, df_p["mean_cv_f1"])):
        ax1.text(val + 0.012, rect.get_y() + rect.get_height() / 2, f"{val:.3f}", va="center", ha="left", fontsize=7.8)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(short_names)
    ax1.invert_yaxis()
    ax1.set_xlim(0.0, 1.05)
    ax1.set_xlabel("Skor Rata-Rata 5-Fold CV")
    ax1.set_title("B. Perbandingan CV ROC-AUC dan F1", fontweight="bold")
    ax1.grid(True, axis="x", linestyle=":", alpha=0.5)
    ax1.legend(loc="upper right", fontsize=8.0, frameon=True)

    # Panel C: Brier Score (lebih rendah lebih baik)
    ax2 = axes[2]
    b_colors = ["#7F8C8D", "#5DADE2", "#1B4F72", "#C0392B", "#E67E22", "#8E44AD"]
    bars_br = ax2.barh(y_pos, df_p["mean_cv_brier"], color=b_colors, edgecolor="black", linewidth=0.5)
    for rect, val in zip(bars_br, df_p["mean_cv_brier"]):
        ax2.text(val + 0.004, rect.get_y() + rect.get_height() / 2, f"{val:.4f}", va="center", ha="left", fontsize=8.2)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(short_names)
    ax2.invert_yaxis()
    ax2.set_xlim(0.0, max(df_p["mean_cv_brier"]) * 1.24)
    ax2.set_xlabel("Brier Score (lebih rendah lebih baik)")
    ax2.set_title("C. Kalibrasi Probabilitas (CV Brier Score)", fontweight="bold")
    ax2.grid(True, axis="x", linestyle=":", alpha=0.5)

    fig.suptitle(
        "Perbandingan Adil Baseline dan Kandidat Model pada 5-Fold Stratified CV (Development Set, n = 3.539)",
        fontsize=11.0,
        fontweight="bold",
    )
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_final_test_evaluation(
    y_test: np.ndarray,
    prob_final: np.ndarray,
    prob_dummy: np.ndarray,
    save_path: Path | None = None,
) -> Path:
    """Gambar 3: Evaluasi final satu kali pada Test Set (n=885) untuk model terpilih."""
    out = save_path or (FIGURES_DIR / "03_final_test_roc_pr_confusion.png")
    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.7), constrained_layout=True)

    ap_final = average_precision_score(y_test, prob_final)
    ap_dum = average_precision_score(y_test, prob_dummy)
    auc_final = roc_auc_score(y_test, prob_final)

    # Panel A: PR Curve
    ax0 = axes[0]
    prec, rec, _ = precision_recall_curve(y_test, prob_final)
    ax0.plot(rec, prec, color="#922B21", linewidth=2.3, label=f"LogReg C=0.3 (AP = {ap_final:.4f})")
    ax0.axhline(y_test.mean(), color="#566573", linestyle=":", linewidth=1.4, label=f"Dummy Prior (AP = {ap_dum:.4f})")
    ax0.set_xlim(0.0, 1.0)
    ax0.set_ylim(0.25, 1.02)
    ax0.set_title("A. Kurva Precision-Recall (Test Set)", fontweight="bold")
    ax0.set_xlabel("Recall (Proporsi Dropout Terdeteksi)")
    ax0.set_ylabel("Precision (Ketepatan Prediksi Positif)")
    ax0.grid(True, linestyle=":", alpha=0.5)
    ax0.legend(loc="lower left", fontsize=8.3, frameon=True)

    # Panel B: ROC Curve
    ax1 = axes[1]
    fpr, tpr, _ = roc_curve(y_test, prob_final)
    ax1.plot(fpr, tpr, color="#1F618D", linewidth=2.3, label=f"LogReg C=0.3 (ROC-AUC = {auc_final:.4f})")
    ax1.plot([0, 1], [0, 1], color="#566573", linestyle=":", linewidth=1.4, label="Acak (AUC = 0,5000)")
    ax1.set_xlim(0.0, 1.0)
    ax1.set_ylim(0.0, 1.02)
    ax1.set_title("B. Kurva ROC (Test Set)", fontweight="bold")
    ax1.set_xlabel("False Positive Rate (1 - Specificity)")
    ax1.set_ylabel("True Positive Rate (Recall)")
    ax1.grid(True, linestyle=":", alpha=0.5)
    ax1.legend(loc="lower right", fontsize=8.3, frameon=True)

    # Panel C: Confusion Matrix (@0.50)
    ax2 = axes[2]
    cm = confusion_matrix(y_test, (prob_final >= 0.50).astype(int), labels=[0, 1])
    annot = np.array([
        [f"TN = {cm[0,0]}\n({cm[0,0]/len(y_test)*100:.1f}%)", f"FP = {cm[0,1]}\n({cm[0,1]/len(y_test)*100:.1f}%)"],
        [f"FN = {cm[1,0]}\n({cm[1,0]/len(y_test)*100:.1f}%)", f"TP = {cm[1,1]}\n({cm[1,1]/len(y_test)*100:.1f}%)"],
    ])
    sns.heatmap(
        cm,
        annot=annot,
        fmt="",
        cmap="Blues",
        cbar=False,
        ax=ax2,
        xticklabels=["Pred 0 (Non-DO)", "Pred 1 (Dropout)"],
        yticklabels=["Aktual 0 (Non-DO)", "Aktual 1 (Dropout)"],
        annot_kws={"fontsize": 10.0, "fontweight": "bold"},
    )
    ax2.set_title("C. Confusion Matrix (@ t = 0,50)", fontweight="bold")

    fig.suptitle(
        f"Evaluasi Final Satu Kali LogisticRegression (C=0,3) pada Test Set Terkunci (n = {len(y_test)}, Dipakai Ulang sejak P11-P12)",
        fontsize=10.8,
        fontweight="bold",
    )
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out


def plot_subgroup_and_error_profile(
    df_subgroups: pd.DataFrame,
    df_test: pd.DataFrame,
    prob_final: np.ndarray,
    save_path: Path | None = None,
) -> Path:
    """Gambar 4: Audit performa seluruh subkelompok dengan 95% Wilson CI & sebaran probabilitas per kelas asli."""
    out = save_path or (FIGURES_DIR / "04_subgroup_and_error_profile.png")
    fig, axes = plt.subplots(1, 2, figsize=(15.4, 6.2), constrained_layout=True)

    # Panel A: Seluruh kelompok demografis + 95% Wilson CI + penjelasan tanda bintang
    ax0 = axes[0]
    sub_plot = df_subgroups[df_subgroups["evidence_status"] != "SINGLE_CLASS_AUDIT"].copy().reset_index(drop=True)
    name_id = {
        "Gender": "Gender",
        "Scholarship holder": "Beasiswa",
        "Kelompok Usia": "Usia",
        "Displaced": "Perantau",
        "Internasional": "Internasional",
    }
    labels_sg = [
        f"{name_id.get(r['subgroup_name'], r['subgroup_name'])}: {r['subgroup_value']} "
        f"(n={int(r['n_total'])}, pos={int(r['n_positive'])})"
        + ("*" if r["evidence_status"] == "INSUFFICIENT_EVIDENCE" else "")
        for _, r in sub_plot.iterrows()
    ]
    y_pos = np.arange(len(sub_plot))
    h = 0.36

    rec_vals = sub_plot["recall"].to_numpy(dtype=float)
    rec_err_lo = np.maximum(0.0, rec_vals - sub_plot["recall_ci_lower"].to_numpy(dtype=float))
    rec_err_hi = np.maximum(0.0, sub_plot["recall_ci_upper"].to_numpy(dtype=float) - rec_vals)

    fpr_vals = sub_plot["fpr"].to_numpy(dtype=float)
    fpr_err_lo = np.maximum(0.0, fpr_vals - sub_plot["fpr_ci_lower"].to_numpy(dtype=float))
    fpr_err_hi = np.maximum(0.0, sub_plot["fpr_ci_upper"].to_numpy(dtype=float) - fpr_vals)

    ax0.barh(
        y_pos - h / 2,
        rec_vals,
        xerr=[rec_err_lo, rec_err_hi],
        height=h,
        color="#2E86C1",
        edgecolor="black",
        linewidth=0.5,
        error_kw={"ecolor": "#1B4F72", "elinewidth": 1.1, "capsize": 2.5},
        label="Recall + 95% Wilson CI",
    )
    ax0.barh(
        y_pos + h / 2,
        fpr_vals,
        xerr=[fpr_err_lo, fpr_err_hi],
        height=h,
        color="#D35400",
        edgecolor="black",
        linewidth=0.5,
        error_kw={"ecolor": "#7E2F0E", "elinewidth": 1.1, "capsize": 2.5},
        label="FPR + 95% Wilson CI",
    )
    for idx_r, row in sub_plot.iterrows():
        x_rec_lbl = max(float(row["recall"]), float(row["recall_ci_upper"])) + 0.015
        x_fpr_lbl = max(float(row["fpr"]), float(row["fpr_ci_upper"])) + 0.015
        ax0.text(x_rec_lbl, y_pos[idx_r] - h / 2, f"{row['recall']:.3f}", va="center", ha="left", fontsize=7.6)
        ax0.text(x_fpr_lbl, y_pos[idx_r] + h / 2, f"{row['fpr']:.3f}", va="center", ha="left", fontsize=7.6)

    ax0.set_yticks(y_pos)
    ax0.set_yticklabels(labels_sg, fontsize=8.0)
    ax0.invert_yaxis()
    ax0.set_xlim(0.0, 1.09)
    ax0.set_xlabel("Nilai Metrik + 95% Wilson CI (@ t = 0,50)\n* INSUFFICIENT_EVIDENCE (n_total<50, n_pos<30, atau n_neg<30)", fontsize=8.6)
    ax0.set_title("A. Audit Seluruh Subkelompok: Recall vs FPR + 95% Wilson CI", fontweight="bold")
    ax0.grid(True, axis="x", linestyle=":", alpha=0.5)
    ax0.legend(loc="lower right", fontsize=8.0, frameon=True)

    # Panel B: Distribusi probabilitas prediksi pada Test Set dipisah menurut Target asli 3 kelas
    ax1 = axes[1]
    plot_df = pd.DataFrame({
        "Target Asli": df_test[TARGET_COL].to_numpy(),
        "Probabilitas Prediksi Dropout": prob_final,
    })
    for cls_name, color, linestyle in [("Dropout", "#C0392B", "-"), ("Enrolled", "#D68910", "--"), ("Graduate", "#1E8449", "-.")]:
        vals = plot_df.loc[plot_df["Target Asli"] == cls_name, "Probabilitas Prediksi Dropout"]
        sns.kdeplot(vals, ax=ax1, color=color, linestyle=linestyle, linewidth=2.1, label=f"{cls_name} (n={len(vals)})", clip=(0.0, 1.0))
    ax1.axvline(0.50, color="black", linestyle=":", linewidth=1.4, label="Ambang Evaluasi t = 0,50")
    ax1.set_xlim(0.0, 1.0)
    ax1.set_xlabel("Probabilitas Prediksi P(Dropout) dari LogReg C=0,3")
    ax1.set_ylabel("Kepadatan Estimasi (KDE)")
    ax1.set_title("B. Sebaran Probabilitas Test per Kelas Asli", fontweight="bold")
    ax1.grid(True, linestyle=":", alpha=0.5)
    ax1.legend(loc="upper center", fontsize=8.2, frameon=True)

    fig.suptitle(
        f"Audit Kelompok dan Profil Ketidakpastian Kelas Enrolled pada Test Set (n = {len(df_test)})",
        fontsize=11.0,
        fontweight="bold",
    )
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return out
