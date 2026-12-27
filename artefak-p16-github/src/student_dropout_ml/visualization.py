"""Automated 300-DPI generation of all 5 multi-panel article figures strictly from actual CSV outputs."""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, precision_recall_curve, roc_auc_score, roc_curve

from .config import FIGURES_DIR, RAW_DATA_PATH, TABLES_DIR, TARGET_COL
from .data import load_raw_dataset


def _require(path: Path) -> Path:
    if not path.is_file():
        raise FileNotFoundError(f"Required experiment artifact not found: {path}")
    return path


def plot_article_fig01(target_csv: Path, raw_csv: Path, out_path: Path) -> Path:
    """Gambar 1: (a) Distribusi 3 kelas asli & target biner; (b) Boxplot MK lulus Semester 1 per kelas."""
    df_t = pd.read_csv(_require(target_csv))
    df_raw = load_raw_dataset(_require(raw_csv), verify_hash=True)

    order = ["Graduate", "Dropout", "Enrolled"]
    df_t = df_t.set_index("target_class").reindex(order).reset_index()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=300)
    colors = ["#1b9e8a", "#c0392b", "#f0b429"]
    labels = ["Graduate\n(Bukan Dropout=0)", "Dropout\n(Target=1)", "Enrolled*\n(Bukan Dropout=0)"]

    bars = ax1.bar(range(3), df_t["count"], color=colors, edgecolor="#1e293b", linewidth=1.0, width=0.58)
    bars[2].set_hatch("//")
    ax1.set_xticks(range(3))
    ax1.set_xticklabels(labels, fontsize=8.8)
    ax1.set_ylabel("Jumlah Mahasiswa", fontsize=9.5)
    ax1.set_title(f"(a) Distribusi Target Asli (N = {int(df_t['count'].sum()):,})", fontsize=10.2, fontweight="bold")
    ax1.set_ylim(0, df_t["count"].max() * 1.22)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    for i, r in df_t.iterrows():
        ax1.text(
            i,
            r["count"] + 45,
            f"{int(r['count']):,}\n({r['percentage']:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
        )

    col_app = "Curricular units 1st sem (approved)"
    groups = [df_raw.loc[df_raw[TARGET_COL] == cls, col_app].to_numpy() for cls in order]
    bp = ax2.boxplot(
        groups,
        patch_artist=True,
        widths=0.48,
        medianprops=dict(color="#111827", linewidth=2.0),
        flierprops=dict(marker="o", markersize=3.5, alpha=0.45, markeredgecolor="#64748b"),
    )
    for idx, patch in enumerate(bp["boxes"]):
        patch.set_facecolor(colors[idx])
        patch.set_edgecolor("#1e293b")
        if idx == 2:
            patch.set_hatch("//")
    ax2.set_xticks([1, 2, 3])
    ax2.set_xticklabels(["Graduate", "Dropout", "Enrolled*"], fontsize=9.2)
    ax2.set_ylabel("SKS / Mata Kuliah Lulus Sem. 1", fontsize=9.5)
    ax2.set_title("(b) Capaian Lulus Semester 1 per Kelas", fontsize=10.2, fontweight="bold")
    ax2.grid(axis="y", linestyle="--", alpha=0.35)

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def plot_article_fig02(cv_csv: Path, timing_csv: Path, out_path: Path) -> Path:
    """Gambar 2: (a) 5-Fold CV AP vs Train AP (10 model); (b) Mean CV Brier vs Median Fit Time (Dev-only)."""
    df_cv = pd.read_csv(_require(cv_csv)).sort_values("mean_cv_ap", ascending=True).reset_index(drop=True)
    df_tm = pd.read_csv(_require(timing_csv))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 5.2), dpi=300, gridspec_kw={"width_ratios": [1.35, 1.0]})

    y = np.arange(len(df_cv))
    palette = []
    for m in df_cv["model"]:
        if "C=0.3" in m:
            palette.append("#1f4e78")
        elif "GradientBoosting (tuned" in m:
            palette.append("#1e7e4f")
        elif "Dummy" in m:
            palette.append("#94a3b8")
        elif "RandomForest (tuned" in m:
            palette.append("#c85a17")
        elif "MLP" in m:
            palette.append("#7e3f98")
        elif "DecisionTree (tuned" in m:
            palette.append("#c9a227")
        else:
            palette.append("#64748b")

    ax1.barh(
        y,
        df_cv["mean_cv_ap"],
        xerr=df_cv["sd_cv_ap"],
        height=0.62,
        color=palette,
        edgecolor="#1e293b",
        linewidth=0.7,
        error_kw=dict(ecolor="#111827", lw=1.0, capsize=2.5),
        label="Mean CV AP (±1 SD)",
    )
    ax1.scatter(
        df_cv["mean_train_ap"],
        y,
        marker="D",
        s=36,
        facecolor="white",
        edgecolor="#b91c1c",
        linewidth=1.3,
        zorder=4,
        label="Mean Train AP",
    )
    ax1.set_yticks(y)
    ax1.set_yticklabels(df_cv["model"], fontsize=8.0)
    ax1.set_xlim(0.25, 1.15)
    ax1.set_xlabel("Average Precision (AP)", fontsize=9.2)
    ax1.set_title("(a) 5-Fold CV vs Train AP (n = 3.539)", fontsize=10.2, fontweight="bold")
    ax1.grid(axis="x", linestyle="--", alpha=0.3)
    ax1.legend(loc="lower right", fontsize=7.8)
    for i, r in df_cv.iterrows():
        x_txt = max(r["mean_cv_ap"] + r["sd_cv_ap"], r["mean_train_ap"]) + 0.015
        ax1.text(
            x_txt,
            i,
            f"{r['mean_cv_ap']:.4f}",
            va="center",
            ha="left",
            fontsize=7.6,
            fontweight="bold" if "C=0.3" in r["model"] else "normal",
            color="#1f4e78" if "C=0.3" in r["model"] else "#111827",
        )

    # Panel (b): Brier vs Median single-fit time (Dev-only)
    merged = pd.merge(df_tm, df_cv[["model", "mean_cv_brier"]], on="model", how="left")
    # Fallback matching for tuned vs default timing rows if needed
    brier_lookup = df_cv.set_index("model")["mean_cv_brier"].to_dict()
    for idx, r in merged.iterrows():
        if pd.isna(r["mean_cv_brier"]):
            merged.at[idx, "mean_cv_brier"] = brier_lookup.get(r["model"], np.nan)

    markers = {"Dummy": "x", "LogisticRegression": "*", "DecisionTree": "v", "RandomForest": "s", "GradientBoosting": "^", "MLP": "o"}
    mcolors = {"Dummy": "#64748b", "LogisticRegression": "#1f4e78", "DecisionTree": "#c9a227", "RandomForest": "#c85a17", "GradientBoosting": "#1e7e4f", "MLP": "#7e3f98"}
    for _, r in merged.dropna(subset=["mean_cv_brier"]).iterrows():
        fam = next((k for k in markers if k in r["model"]), "MLP")
        sz = 150 if fam == "LogisticRegression" else 70
        ax2.scatter(
            r["fit_median_sec"],
            r["mean_cv_brier"],
            marker=markers[fam],
            s=sz,
            color=mcolors[fam],
            edgecolor="#111827" if markers[fam] != "x" else None,
            zorder=4,
        )
        short = r["model"].split(" (")[0]
        if "C=0.3" in r["model"]:
            short = "LogReg (C=0.3)*"
        ax2.annotate(
            short,
            (r["fit_median_sec"], r["mean_cv_brier"]),
            textcoords="offset points",
            xytext=(6, 4 if fam != "GradientBoosting" else -10),
            fontsize=7.8,
            fontweight="bold" if fam == "LogisticRegression" else "normal",
            color=mcolors[fam],
        )
    ax2.set_xscale("log")
    ax2.set_xlabel("Median Waktu Fit Tunggal (dtk, log)", fontsize=9.2)
    ax2.set_ylabel("Mean CV Brier Score (lebih rendah lebih baik)", fontsize=9.2)
    ax2.set_title("(b) Kalibrasi vs Biaya Waktu Fit", fontsize=10.2, fontweight="bold")
    ax2.grid(True, which="both", linestyle="--", alpha=0.3)

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def plot_article_fig03(test_preds_csv: Path, test_eval_csv: Path, out_path: Path) -> Path:
    """Gambar 3: (a) Kurva PR Test (n=885); (b) Kurva ROC Test (n=885); (c) CM LogReg C=0.3 (@0.50)."""
    df_p = pd.read_csv(_require(test_preds_csv))
    df_e = pd.read_csv(_require(test_eval_csv))

    y_true = df_p["y_true"].to_numpy()
    prev = float(y_true.mean())

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(12.6, 4.1), dpi=300, gridspec_kw={"width_ratios": [1.05, 1.05, 0.95]})

    specs = [
        ("prob_logreg_c03", "LogReg C=0.3*", "#1f4e78", "-", 2.2),
        ("prob_mlp_es", "MLP (32,)", "#7e3f98", "--", 1.7),
        ("prob_gb_tuned", "GB (tuned)", "#1e7e4f", "-.", 1.7),
        ("prob_rf_tuned", "RF (tuned)", "#c85a17", ":", 1.8),
        ("prob_dt_tuned", "DT (tuned)", "#c9a227", "-.", 1.5),
    ]
    ax1.axhline(prev, color="#94a3b8", linestyle="--", lw=1.1, label=f"Dummy ({prev:.3f})")
    ax2.plot([0, 1], [0, 1], color="#94a3b8", linestyle="--", lw=1.1)

    for col, lbl, clr, ls, lw in specs:
        if col not in df_p.columns:
            continue
        p = df_p[col].to_numpy()
        ap = average_precision_score(y_true, p)
        auc = roc_auc_score(y_true, p)
        prec, rec, _ = precision_recall_curve(y_true, p)
        fpr, tpr, _ = roc_curve(y_true, p)
        ax1.plot(rec, prec, color=clr, linestyle=ls, lw=lw, label=f"{lbl} ({ap:.3f})")
        ax2.plot(fpr, tpr, color=clr, linestyle=ls, lw=lw, label=f"{lbl} ({auc:.3f})")

    ax1.set_title("(a) Kurva PR Test (n = 885)", fontsize=10.0, fontweight="bold")
    ax1.set_xlabel("Recall"); ax1.set_ylabel("Precision"); ax1.set_xlim(0, 1); ax1.set_ylim(0.28, 1.03)
    ax1.grid(alpha=0.25); ax1.legend(fontsize=7.3, loc="lower left")

    ax2.set_title("(b) Kurva ROC Test (n = 885)", fontsize=10.0, fontweight="bold")
    ax2.set_xlabel("False Positive Rate"); ax2.set_ylabel("True Positive Rate"); ax2.set_xlim(0, 1); ax2.set_ylim(0, 1.03)
    ax2.grid(alpha=0.25); ax2.legend(fontsize=7.3, loc="lower right")

    row = df_e[df_e["model"].str.contains("C=0.3")].iloc[0]
    tn, fp, fn, tp = int(row["tn"]), int(row["fp"]), int(row["fn"]), int(row["tp"])
    fp_enr = int(row["fp_from_enrolled"])
    cm = np.array([[tn, fp], [fn, tp]])
    ax3.imshow(cm, cmap="Blues", vmin=0, vmax=max(tn, tp) * 1.15)
    ax3.set_xticks([0, 1]); ax3.set_yticks([0, 1])
    ax3.set_xticklabels(["Pred: 0", "Pred: 1"], fontsize=8.8)
    ax3.set_yticklabels(["Aktual: 0", "Aktual: 1"], fontsize=8.8)
    ax3.set_title("(c) CM LogReg C=0.3 (@0.50)", fontsize=10.0, fontweight="bold")
    spec_pct = tn / (tn + fp) * 100.0
    fnr_pct = fn / (fn + tp) * 100.0
    rec_pct = tp / (fn + tp) * 100.0
    cell_texts = [
        [f"TN = {tn}\n({spec_pct:.2f}%)", f"FP = {fp}\n({fp_enr} Enrolled)"],
        [f"FN = {fn}\n({fnr_pct:.2f}%)", f"TP = {tp}\n({rec_pct:.2f}%)"],
    ]
    for i in range(2):
        for j in range(2):
            val = cm[i, j]
            ax3.text(j, i, cell_texts[i][j], ha="center", va="center",
                     color="white" if val > cm.max() * 0.6 else "#0f172a", fontsize=8.8, fontweight="bold")

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def plot_article_fig04(sub_csv: Path, out_path: Path) -> Path:
    """Gambar 4: Audit subkelompok demografis Wilson 95% CI: (a) Recall; (b) False Positive Rate."""
    df = pd.read_csv(_require(sub_csv))
    sub = df[df["evidence_status"].isin(["SCREENING_OK", "INSUFFICIENT_EVIDENCE"])].copy()
    sub["label"] = (
        sub["subgroup_name"] + ": " + sub["subgroup_value"]
        + np.where(sub["evidence_status"] == "INSUFFICIENT_EVIDENCE", "*", "")
    )
    y = np.arange(len(sub))
    cols = ["#c85a17" if st == "INSUFFICIENT_EVIDENCE" else "#1b7a78" for st in sub["evidence_status"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.6, 5.2), dpi=300, sharey=True)

    rec = sub["recall"].to_numpy() * 100.0
    rec_lo = rec - sub["recall_ci_lower"].to_numpy() * 100.0
    rec_hi = sub["recall_ci_upper"].to_numpy() * 100.0 - rec
    ax1.barh(y, rec, xerr=[rec_lo, rec_hi], height=0.62, color=cols, edgecolor="#1e293b", lw=0.6,
             error_kw=dict(ecolor="#0f172a", lw=1.0, capsize=2.5))
    ax1.set_yticks(y); ax1.set_yticklabels(sub["label"], fontsize=8.2); ax1.invert_yaxis()
    ax1.set_xlim(0, 108)
    ax1.set_xlabel("Recall (%) — Wilson 95% CI")
    ax1.set_title("(a) Recall per Subkelompok (* = INSUFFICIENT_EVIDENCE)", fontsize=9.8, fontweight="bold")
    ax1.grid(axis="x", linestyle="--", alpha=0.3)
    for i, (v, hi) in enumerate(zip(rec, sub["recall_ci_upper"].to_numpy() * 100.0)):
        ax1.text(hi + 1.5, i, f"{v:.1f}%", va="center", ha="left", fontsize=7.8, fontweight="bold")

    fpr = sub["fpr"].to_numpy() * 100.0
    fpr_lo = fpr - sub["fpr_ci_lower"].to_numpy() * 100.0
    fpr_hi = sub["fpr_ci_upper"].to_numpy() * 100.0 - fpr
    ax2.barh(y, fpr, xerr=[fpr_lo, fpr_hi], height=0.62, color=cols, edgecolor="#1e293b", lw=0.6,
             error_kw=dict(ecolor="#0f172a", lw=1.0, capsize=2.5))
    ax2.set_xlim(0, 34)
    ax2.set_xlabel("False Positive Rate (%) — Wilson 95% CI")
    ax2.set_title("(b) False Positive Rate per Subkelompok", fontsize=9.8, fontweight="bold")
    ax2.grid(axis="x", linestyle="--", alpha=0.3)
    for i, (v, hi) in enumerate(zip(fpr, sub["fpr_ci_upper"].to_numpy() * 100.0)):
        ax2.text(hi + 0.6, i, f"{v:.1f}%", va="center", ha="left", fontsize=7.8, fontweight="bold")

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def plot_article_fig05(cal_bins_csv: Path, cal_sum_csv: Path, coef_csv: Path, out_path: Path) -> Path:
    """Gambar 5: (a) Diagram Reliabilitas OOF 10-bin Dev (n=3.539); (b) Top-10 Koefisien Log-Odds LogReg."""
    df_bins = pd.read_csv(_require(cal_bins_csv))
    df_sum = pd.read_csv(_require(cal_sum_csv))
    df_coef = pd.read_csv(_require(coef_csv))

    ece_map = df_sum.set_index("model")["oof_ece_10bin"].to_dict()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.9), dpi=300, gridspec_kw={"width_ratios": [1.0, 1.15]})

    ax1.plot([0, 1], [0, 1], color="#64748b", linestyle="--", lw=1.2, label="Ideal (y=x)")
    style_map = {
        "LogisticRegression (C=0.3, P12)": ("LogReg C=0.3*", "#1f4e78", "o"),
        "GradientBoosting (tuned Nested-CV)": ("GB (Nested-CV)", "#1e7e4f", "^"),
        "RandomForest (tuned Nested-CV)": ("RF (Nested-CV)", "#c85a17", "s"),
        "MLPClassifier ((32,) ReLU, ES)": ("MLP ((32,))", "#7e3f98", "D"),
        "DecisionTree (tuned Nested-CV)": ("DT (Nested-CV)", "#c9a227", "v"),
    }
    for mname, (short, clr, mk) in style_map.items():
        sub = df_bins[df_bins["model"] == mname].sort_values("mean_pred_prob")
        if len(sub) == 0:
            continue
        ece = ece_map.get(mname, np.nan)
        ax1.plot(sub["mean_pred_prob"], sub["observed_dropout_rate"], marker=mk, markersize=5, lw=1.5, color=clr,
                 label=f"{short} (ECE={ece:.3f})")
    ax1.set_xlim(0, 1); ax1.set_ylim(0, 1)
    ax1.set_xlabel("Rata-rata Probabilitas Prediksi")
    ax1.set_ylabel("Proporsi Dropout Teramati")
    ax1.set_title("(a) Diagram Reliabilitas OOF Dev (n = 3.539)", fontsize=10.0, fontweight="bold")
    ax1.grid(alpha=0.25); ax1.legend(fontsize=7.3, loc="upper left")

    # Top-10 numeric/binary predictors by |beta|
    sub_c = df_coef[df_coef["scale_group"].isin(["numeric_standardized_1SD", "binary_indicator_01"])].copy()
    sub_c = sub_c.reindex(sub_c["abs_beta"].sort_values(ascending=False).index).head(10)
    sub_c = sub_c.iloc[::-1].reset_index(drop=True)
    y2 = np.arange(len(sub_c))
    vals = sub_c["beta_log_odds"].to_numpy()
    bcols = ["#c0392b" if v > 0 else "#2563eb" for v in vals]
    ax2.barh(y2, vals, color=bcols, edgecolor="#1e293b", lw=0.6, height=0.62)
    ax2.axvline(0, color="#111827", lw=0.9)
    ax2.set_yticks(y2)
    ax2.set_yticklabels(
        [f"{r['feature_clean']} ({'num' if 'numeric' in r['scale_group'] else 'bin'})" for _, r in sub_c.iterrows()],
        fontsize=7.6,
    )
    ax2.set_xlabel("Koefisien Log-Odds (beta, Fit Dev n = 3.539)")
    ax2.set_title("(b) Top-10 Prediktor Numerik/Biner (Non-Kausal)", fontsize=10.0, fontweight="bold")
    ax2.set_xlim(min(vals) - 0.55, max(vals) + 0.45)
    ax2.grid(axis="x", linestyle="--", alpha=0.3)
    for i, v in enumerate(vals):
        ha = "left" if v >= 0 else "right"
        off = 0.04 if v >= 0 else -0.04
        ax2.text(v + off, i, f"{v:.3f}", va="center", ha=ha, fontsize=7.7)

    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def generate_all_article_figures() -> list[Path]:
    """Generate all 5 publication article figures strictly from actual CSV artifacts."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    return [
        plot_article_fig01(TABLES_DIR / "target_distribution.csv", RAW_DATA_PATH, FIGURES_DIR / "article_fig01.png"),
        plot_article_fig02(TABLES_DIR / "cv_model_comparison.csv", TABLES_DIR / "timing_benchmark_dev_only.csv", FIGURES_DIR / "article_fig02.png"),
        plot_article_fig03(TABLES_DIR / "historical_test_predictions.csv", TABLES_DIR / "historical_test_evaluation.csv", FIGURES_DIR / "article_fig03.png"),
        plot_article_fig04(TABLES_DIR / "subgroup_evaluation.csv", FIGURES_DIR / "article_fig04.png"),
        plot_article_fig05(TABLES_DIR / "oof_calibration_bins.csv", TABLES_DIR / "oof_calibration_summary.csv", TABLES_DIR / "logreg_coefficients_dev.csv", FIGURES_DIR / "article_fig05.png"),
    ]
