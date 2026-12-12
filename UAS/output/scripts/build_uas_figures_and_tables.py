"""Menghasilkan 4 gambar publikasi 300 DPI (ukuran 1:1 lebar cetak A4 KONSTELASI, ramah cetak hitam-putih, panel (a)/(b)/(c), koma desimal) dan 5 tabel CSV siap publikasi di UAS/output/."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import confusion_matrix, precision_recall_curve, roc_curve
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.tree import DecisionTreeClassifier

WORKSPACE = Path(r"c:\fadli\smt5\mesin-learning")
P14_ROOT = WORKSPACE / "Pertemuan 14" / "241730042_Fadli_Hifziansyah_Proyek_P14"
UAS_OUT = WORKSPACE / "UAS" / "output"
EXP_DIR = UAS_OUT / "experiments"
FIG_DIR = UAS_OUT / "figures"
TBL_DIR = UAS_OUT / "tables"
FIG_DIR.mkdir(parents=True, exist_ok=True)
TBL_DIR.mkdir(parents=True, exist_ok=True)

if str(P14_ROOT) not in sys.path:
    sys.path.insert(0, str(P14_ROOT))

from src.config import CV_N_SPLITS, RAW_DATA_PATH, SEED, TARGET_COL, THRESHOLD_DEFAULT
from src.data_loader import create_locked_split, load_raw_dataset
from src.models import build_pipeline, get_base_candidates

# Configure typography to match KONSTELASI (Times New Roman, ~10 pt at 6.25-inch width, line width >= 0.8 pt)
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 9.5,
    "axes.titlesize": 10.0,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.8,
    "ytick.labelsize": 8.8,
    "legend.fontsize": 8.3,
    "axes.linewidth": 0.9,
    "lines.linewidth": 1.6,
    "grid.linewidth": 0.5,
    "savefig.dpi": 300,
})


def fmt_id(val: float, digits: int = 4) -> str:
    return f"{val:.{digits}f}".replace(".", ",")


def comma_formatter(decimals: int = 2):
    return mticker.FuncFormatter(lambda x, _pos: f"{x:.{decimals}f}".replace(".", ","))


def main() -> None:
    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    locked = create_locked_split(df, seed=SEED)
    X_dev, X_test = locked["X_dev"], locked["X_test"]
    y_dev, y_test = locked["y_dev"], locked["y_test"]

    cv_sum = pd.read_csv(EXP_DIR / "01_uas_cv_all_models_summary.csv")
    timing_df = pd.read_csv(EXP_DIR / "03_uas_repeated_timing_all_models.csv")
    paired_df = pd.read_csv(EXP_DIR / "04_uas_paired_fold_diff_vs_logreg.csv")
    test_df = pd.read_csv(EXP_DIR / "05_uas_final_test_all_families.csv")
    case_df = pd.read_csv(EXP_DIR / "06_uas_cross_family_case_comparison.csv")
    sens_df = pd.read_csv(EXP_DIR / "07_uas_sensitivity_no_enrolled_all_models.csv")
    sub_df = pd.read_csv(P14_ROOT / "outputs" / "tables" / "09_subgroup_audit_test.csv")

    # =========================================================================
    # FIGURE 1: Distribusi Kelas Asli & Sebaran Mata Kuliah Lulus Semester 1
    # =========================================================================
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 2.85), constrained_layout=True)

    ax0 = axes[0]
    cats = ["Graduate\n(Bukan Dropout=0)", "Dropout\n(Target=1)", "Enrolled*\n(Bukan Dropout=0)"]
    keys = ["Graduate", "Dropout", "Enrolled"]
    counts = [int((df[TARGET_COL] == k).sum()) for k in keys]
    pcts = [c / len(df) * 100.0 for c in counts]
    colors_c = ["#d9d9d9", "#333333", "#8c8c8c"]
    hatches_c = ["", "//", ".."]
    bars = ax0.bar(cats, counts, color=colors_c, edgecolor="#111111", linewidth=1.0, width=0.58)
    for b, h, c, pct in zip(bars, hatches_c, counts, pcts):
        b.set_hatch(h)
        ax0.text(
            b.get_x() + b.get_width() / 2,
            c + 45,
            f"{c:,}".replace(",", ".") + f"\n({fmt_id(pct, 2)}%)",
            ha="center",
            va="bottom",
            fontsize=8.2,
            fontweight="bold",
        )
    ax0.set_ylim(0, 2650)
    ax0.set_ylabel("Jumlah Mahasiswa")
    ax0.set_title("(a) Distribusi Target Asli (N = 4.424)", fontweight="bold")
    ax0.grid(axis="y", linestyle="--", alpha=0.45)
    ax0.set_axisbelow(True)

    ax1 = axes[1]
    col_app = "Curricular units 1st sem (approved)"
    data_box = [df.loc[df[TARGET_COL] == k, col_app].to_numpy() for k in keys]
    bp = ax1.boxplot(
        data_box,
        tick_labels=["Graduate", "Dropout", "Enrolled*"],
        patch_artist=True,
        widths=0.48,
        medianprops={"color": "#000000", "linewidth": 1.8},
        boxprops={"edgecolor": "#111111", "linewidth": 1.0},
        whiskerprops={"color": "#111111", "linewidth": 1.0},
        capprops={"color": "#111111", "linewidth": 1.0},
        flierprops={"marker": "o", "markersize": 2.5, "alpha": 0.35},
    )
    for patch, col, h in zip(bp["boxes"], colors_c, hatches_c):
        patch.set_facecolor(col)
        patch.set_hatch(h)
    ax1.set_ylabel("SKS / Mata Kuliah Lulus Sem. 1")
    ax1.set_title("(b) Capaian Lulus Semester 1 per Kelas", fontweight="bold")
    ax1.grid(axis="y", linestyle="--", alpha=0.45)
    ax1.set_axisbelow(True)

    fig.savefig(FIG_DIR / "fig01_distribusi_target_dan_fitur_s1.png", bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)

    # =========================================================================
    # FIGURE 2: Perbandingan 5-Fold CV (AP Train vs CV) & Brier vs Waktu Fit
    # =========================================================================
    short_labels = {
        "DummyClassifier (prior)": "Dummy (prior)",
        "DecisionTree (default)": "DT (bawaan)",
        "DecisionTree (tuned Nested-CV)": "DT (Nested-CV)",
        "MLPClassifier ((32,) ReLU, ES)": "MLP ((32,) ReLU)",
        "RandomForest (default, n=200)": "RF (bawaan, n=200)",
        "RandomForest (tuned Nested-CV)": "RF (Nested-CV)",
        "GradientBoosting (default)": "GB (bawaan)",
        "LogisticRegression (C=0.3, P12)": "LogReg (C=0,3)*",
        "LogisticRegression (C=1.0, default)": "LogReg (C=1,0)",
        "GradientBoosting (tuned Nested-CV)": "GB (Nested-CV)",
    }
    cv_sorted = cv_sum.sort_values("mean_cv_ap", ascending=True).reset_index(drop=True)

    fig, axes = plt.subplots(1, 2, figsize=(6.35, 3.65), gridspec_kw={"width_ratios": [1.32, 1.0]}, constrained_layout=True)

    ax0 = axes[0]
    y_pos = np.arange(len(cv_sorted))
    lbls = [short_labels[m] for m in cv_sorted["model"]]
    bar_colors = ["#222222" if "C=0.3" in m else "#b8b8b8" for m in cv_sorted["model"]]
    ax0.barh(
        y_pos,
        cv_sorted["mean_cv_ap"],
        xerr=cv_sorted["sd_cv_ap"],
        height=0.62,
        color=bar_colors,
        edgecolor="#111111",
        linewidth=0.9,
        capsize=2.5,
        error_kw={"elinewidth": 1.0, "ecolor": "#111111"},
        label="Mean CV AP (±1 SD)",
    )
    ax0.scatter(
        cv_sorted["mean_train_ap"],
        y_pos,
        marker="D",
        s=24,
        facecolor="#ffffff",
        edgecolor="#111111",
        linewidth=1.1,
        zorder=4,
        label="Mean Train AP",
    )
    for idx, row in cv_sorted.iterrows():
        ax0.text(
            min(row["mean_cv_ap"] + row["sd_cv_ap"] + 0.012, 0.90),
            idx,
            fmt_id(row["mean_cv_ap"], 4),
            va="center",
            ha="left",
            fontsize=7.6,
            fontweight="bold" if "C=0.3" in row["model"] else "normal",
        )
    ax0.set_yticks(y_pos)
    ax0.set_yticklabels(lbls, fontsize=8.2)
    ax0.set_xlim(0.25, 1.08)
    ax0.xaxis.set_major_formatter(comma_formatter(2))
    ax0.set_xlabel("Average Precision (AP)")
    ax0.set_title("(a) 5-Fold CV vs Train AP (n = 3.539)", fontweight="bold")
    ax0.grid(axis="x", linestyle="--", alpha=0.45)
    ax0.set_axisbelow(True)
    ax0.legend(loc="lower right", frameon=True, fontsize=7.6)

    # Panel (b): Brier Score vs Median Single-Fit Time (log scale) for tuned/representative models
    ax1 = axes[1]
    rep_map = [
        ("DummyClassifier (prior)", "DummyClassifier (prior)", "Dummy", "x"),
        ("LogisticRegression (C=0.3, P12)", "LogisticRegression (C=0.3, P12)", "LogReg (C=0,3)*", "*"),
        ("DecisionTree (tuned Nested-CV)", "DecisionTree (tuned, refit single-fit)", "DT (tuned)", "v"),
        ("RandomForest (tuned Nested-CV)", "RandomForest (tuned, refit single-fit)", "RF (tuned)", "s"),
        ("GradientBoosting (tuned Nested-CV)", "GradientBoosting (tuned, refit single-fit)", "GB (tuned)", "^"),
        ("MLPClassifier ((32,) ReLU, ES)", "MLPClassifier ((32,) ReLU, ES)", "MLP ((32,))", "o"),
    ]
    offsets = {
        "Dummy": (5, -10),
        "LogReg (C=0,3)*": (6, -3),
        "DT (tuned)": (6, 4),
        "RF (tuned)": (-48, 6),
        "GB (tuned)": (-48, -11),
        "MLP ((32,))": (-22, 7),
    }
    for cv_m, tm_m, disp, mk in rep_map:
        brier_v = float(cv_sum.loc[cv_sum["model"] == cv_m, "mean_cv_brier"].iloc[0])
        fit_med = float(timing_df.loc[timing_df["model"] == tm_m, "fit_median_sec"].iloc[0])
        sz = 85 if mk == "*" else 42
        fc = "#111111" if "LogReg" in disp else "#777777"
        ax1.scatter(fit_med, brier_v, marker=mk, s=sz, facecolor=fc, edgecolor="#111111", linewidth=1.0, zorder=4)
        dx, dy = offsets[disp]
        ax1.annotate(
            disp,
            (fit_med, brier_v),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=7.7,
            fontweight="bold" if "LogReg" in disp else "normal",
        )
    ax1.set_xscale("log")
    ax1.set_xlim(0.03, 7.0)
    ax1.set_ylim(0.112, 0.232)
    ax1.yaxis.set_major_formatter(comma_formatter(3))
    ax1.set_xlabel("Median Waktu Fit Tunggal (detik, log)")
    ax1.set_ylabel("Mean CV Brier Score (↓ lebih baik)")
    ax1.set_title("(b) Kalibrasi vs Biaya Waktu Fit", fontweight="bold")
    ax1.grid(True, which="both", linestyle="--", alpha=0.45)
    ax1.set_axisbelow(True)

    fig.savefig(FIG_DIR / "fig02_perbandingan_cv_10_model.png", bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)

    # =========================================================================
    # FIGURE 3: Kurva PR, ROC, & Confusion Matrix pada Test Set (n = 885)
    # =========================================================================
    cv_outer = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)
    base_cands = get_base_candidates(seed=SEED)
    dt_best = GridSearchCV(
        build_pipeline(DecisionTreeClassifier(random_state=SEED)),
        {"classifier__max_depth": [3, 4, 5, 6, 8, None], "classifier__min_samples_leaf": [5, 10, 20, 40]},
        scoring="average_precision", cv=cv_outer, refit=True, n_jobs=-1,
    ).fit(X_dev, y_dev).best_estimator_
    rf_best = GridSearchCV(
        build_pipeline(RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=1)),
        {"classifier__max_depth": [8, 12, None], "classifier__min_samples_leaf": [2, 5, 10], "classifier__max_features": ["sqrt", 0.3]},
        scoring="average_precision", cv=cv_outer, refit=True, n_jobs=-1,
    ).fit(X_dev, y_dev).best_estimator_
    gb_best = GridSearchCV(
        build_pipeline(GradientBoostingClassifier(random_state=SEED)),
        {"classifier__n_estimators": [100, 200], "classifier__learning_rate": [0.05, 0.1], "classifier__max_depth": [2, 3, 4], "classifier__min_samples_leaf": [5, 15]},
        scoring="average_precision", cv=cv_outer, refit=True, n_jobs=-1,
    ).fit(X_dev, y_dev).best_estimator_

    curve_specs = [
        ("LogReg C=0,3*", clone(base_cands["LogisticRegression (C=0.3, P12)"]).fit(X_dev, y_dev), "-", "#111111", 1.9),
        ("MLP (32,)", clone(base_cands["MLPClassifier ((32,) ReLU, ES)"]).fit(X_dev, y_dev), "--", "#333333", 1.4),
        ("GB (tuned)", gb_best, "-.", "#555555", 1.4),
        ("RF (tuned)", rf_best, ":", "#666666", 1.6),
        ("DT (tuned)", dt_best, (0, (3, 1, 1, 1)), "#888888", 1.3),
    ]

    fig, axes = plt.subplots(1, 3, figsize=(6.35, 2.55), constrained_layout=True)
    ax_pr, ax_roc, ax_cm = axes

    lr_prob_test = None
    for lbl, est, ls, col, lw in curve_specs:
        prob = est.predict_proba(X_test)[:, 1]
        if "LogReg" in lbl:
            lr_prob_test = prob
        prec_c, rec_c, _ = precision_recall_curve(y_test, prob)
        fpr_c, tpr_c, _ = roc_curve(y_test, prob)
        row_t = test_df[test_df["model"].str.startswith(lbl.split(" ")[0].replace("LogReg", "LogisticRegression").replace("GB", "GradientBoosting").replace("RF", "RandomForest").replace("DT", "DecisionTree").replace("MLP", "MLPClassifier"))].iloc[0]
        ax_pr.plot(rec_c, prec_c, linestyle=ls, color=col, linewidth=lw, label=f"{lbl} ({fmt_id(row_t['ap'], 3)})")
        ax_roc.plot(fpr_c, tpr_c, linestyle=ls, color=col, linewidth=lw, label=f"{lbl} ({fmt_id(row_t['roc_auc'], 3)})")

    ax_pr.axhline(y_test.mean(), color="#999999", linestyle="--", linewidth=0.9, label=f"Dummy ({fmt_id(y_test.mean(), 3)})")
    ax_pr.set_xlabel("Recall")
    ax_pr.set_ylabel("Precision")
    ax_pr.set_title("(a) Kurva PR Test (n = 885)", fontweight="bold", fontsize=9.2)
    ax_pr.xaxis.set_major_formatter(comma_formatter(1))
    ax_pr.yaxis.set_major_formatter(comma_formatter(1))
    ax_pr.legend(loc="lower left", fontsize=6.6, frameon=True)
    ax_pr.grid(True, linestyle="--", alpha=0.4)

    ax_roc.plot([0, 1], [0, 1], color="#999999", linestyle="--", linewidth=0.9)
    ax_roc.set_xlabel("False Positive Rate")
    ax_roc.set_ylabel("True Positive Rate")
    ax_roc.set_title("(b) Kurva ROC Test (n = 885)", fontweight="bold", fontsize=9.2)
    ax_roc.xaxis.set_major_formatter(comma_formatter(1))
    ax_roc.yaxis.set_major_formatter(comma_formatter(1))
    ax_roc.legend(loc="lower right", fontsize=6.6, frameon=True)
    ax_roc.grid(True, linestyle="--", alpha=0.4)

    cm = confusion_matrix(y_test, (lr_prob_test >= THRESHOLD_DEFAULT).astype(int), labels=[0, 1])
    ax_cm.imshow([[0.15, 0.05], [0.10, 0.28]], cmap="Greys", vmin=0.0, vmax=0.6)
    cell_notes = [
        [f"TN = {cm[0,0]}\n(93,68%)", f"FP = {cm[0,1]}\n(25 Enrolled)"],
        [f"FN = {cm[1,0]}\n(36,62%)", f"TP = {cm[1,1]}\n(63,38%)"],
    ]
    for r in range(2):
        for c in range(2):
            ax_cm.text(c, r, cell_notes[r][c], ha="center", va="center", fontsize=7.8, fontweight="bold", color="#111111")
    ax_cm.set_xticks([0, 1])
    ax_cm.set_xticklabels(["Pred: 0", "Pred: 1"], fontsize=8.0)
    ax_cm.set_yticks([0, 1])
    ax_cm.set_yticklabels(["Aktual: 0", "Aktual: 1"], fontsize=8.0)
    ax_cm.set_title("(c) CM LogReg C=0,3 (@0,50)", fontweight="bold", fontsize=9.2)

    fig.savefig(FIG_DIR / "fig03_evaluasi_test_lintas_keluarga.png", bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)

    # =========================================================================
    # FIGURE 4: Audit Subkelompok Demografis dengan 95% Wilson CI (Test n=885)
    # =========================================================================
    demo_sub = sub_df[sub_df["evidence_status"].isin(["SCREENING_OK", "INSUFFICIENT_EVIDENCE"])].copy().reset_index(drop=True)
    label_map_name = {
        "Gender": "Gender",
        "Scholarship holder": "Beasiswa",
        "Age group": "Usia",
        "Displaced": "Pindahan",
        "International": "Internasional",
    }
    def make_sub_lbl(r) -> str:
        nm = label_map_name.get(str(r["subgroup_name"]), str(r["subgroup_name"]))
        val = str(r["subgroup_value"]).replace("0 (Perempuan)", "Perempuan").replace("1 (Laki-laki)", "Laki-laki")
        star = " *" if r["evidence_status"] == "INSUFFICIENT_EVIDENCE" else ""
        return f"{nm}: {val}{star} (n={int(r['n_total'])}, pos={int(r['n_positive'])})"

    demo_sub["disp_label"] = [make_sub_lbl(r) for _, r in demo_sub.iterrows()]
    demo_sub = demo_sub.iloc[::-1].reset_index(drop=True)

    fig, axes = plt.subplots(1, 2, figsize=(6.35, 3.55), sharey=True, constrained_layout=True)
    y_idx = np.arange(len(demo_sub))

    for ax, col_m, ci_l, ci_u, title_p, x_lbl in [
        (axes[0], "recall", "recall_ci_lower", "recall_ci_upper", "(a) Recall per Subkelompok (95% Wilson CI)", "Recall (TP / [TP + FN])"),
        (axes[1], "fpr", "fpr_ci_lower", "fpr_ci_upper", "(b) FPR per Subkelompok (95% Wilson CI)", "False Positive Rate (FP / [FP + TN])"),
    ]:
        vals = demo_sub[col_m].to_numpy(dtype=float)
        err_low = np.maximum(0.0, vals - demo_sub[ci_l].to_numpy(dtype=float))
        err_high = np.maximum(0.0, demo_sub[ci_u].to_numpy(dtype=float) - vals)
        cols = ["#d9d9d9" if st == "INSUFFICIENT_EVIDENCE" else "#595959" for st in demo_sub["evidence_status"]]
        bars = ax.barh(
            y_idx,
            vals,
            xerr=[err_low, err_high],
            height=0.60,
            color=cols,
            edgecolor="#111111",
            linewidth=0.9,
            capsize=2.5,
            error_kw={"elinewidth": 1.0, "ecolor": "#111111"},
        )
        for b, st in zip(bars, demo_sub["evidence_status"]):
            if st == "INSUFFICIENT_EVIDENCE":
                b.set_hatch("//")
        ax.xaxis.set_major_formatter(comma_formatter(2))
        ax.set_xlabel(x_lbl, fontsize=8.6)
        ax.set_title(title_p, fontweight="bold", fontsize=9.1)
        ax.grid(axis="x", linestyle="--", alpha=0.45)
        ax.set_axisbelow(True)

    axes[0].set_xlim(0.0, 1.02)
    axes[1].set_xlim(0.0, 0.36)
    axes[0].set_yticks(y_idx)
    axes[0].set_yticklabels(demo_sub["disp_label"], fontsize=7.8)
    fig.text(
        0.01,
        -0.02,
        "Keterangan: * = INSUFFICIENT_EVIDENCE (n_total < 50 atau n_positive < 30 atau n_negative < 30; arsiran miring).",
        fontsize=7.6,
        style="italic",
    )

    fig.savefig(FIG_DIR / "fig04_audit_subkelompok_wilson_ci.png", bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)

    # =========================================================================
    # EXPORT PUBLICATION TABLES TO UAS/output/tables/
    # =========================================================================
    cv_sum.to_csv(TBL_DIR / "tabel01_perbandingan_5fold_cv_10_model.csv", index=False)
    paired_df.to_csv(TBL_DIR / "tabel02_selisih_berpasangan_per_fold_vs_logreg.csv", index=False)
    timing_df.to_csv(TBL_DIR / "tabel03_benchmark_waktu_komputasi_berulang.csv", index=False)
    test_df.to_csv(TBL_DIR / "tabel04_evaluasi_test_set_lintas_keluarga.csv", index=False)
    case_df.to_csv(TBL_DIR / "tabel05_studi_kasus_kesalahan_lintas_keluarga.csv", index=False)
    sub_df.to_csv(TBL_DIR / "tabel06_audit_subkelompok_wilson_95ci.csv", index=False)
    sens_df.to_csv(TBL_DIR / "tabel07_sensitivitas_eksploratif_tanpa_enrolled.csv", index=False)

    print("Successfully built 4 publication figures and 7 publication CSV tables!")


if __name__ == "__main__":
    main()
