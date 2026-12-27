"""Automated 300-DPI figure generation strictly from actual experiment CSV/JSON outputs."""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_curve, roc_curve

from .config import FIGURES_DIR, TABLES_DIR


def _require(path: Path) -> Path:
    if not path.is_file():
        raise FileNotFoundError(f"Required experiment artifact not found: {path}")
    return path


def plot_target_distribution(target_csv: Path, out_path: Path) -> Path:
    df = pd.read_csv(_require(target_csv))
    fig, ax = plt.subplots(figsize=(6.8, 3.8), dpi=300)
    colors = ["#0f766e", "#c27820", "#64748b"]
    ax.bar(df["target_class"], df["count"], color=colors[: len(df)], width=0.52)
    ax.set_ylabel("Number of Students (count)")
    ax.set_xlabel("Original Target Category (UCI #697)")
    ax.set_title(f"Original Target Distribution (N = {int(df['count'].sum()):,}; Dropout = positive class)")
    ax.grid(axis="y", alpha=0.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for i, r in df.iterrows():
        ax.text(i, r["count"] + 45, f"{int(r['count']):,}\n({r['percentage']:.2f}%)", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.set_ylim(0, df["count"].max() * 1.22)
    plt.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def plot_cv_model_comparison(cv_csv: Path, out_path: Path) -> Path:
    df = pd.read_csv(_require(cv_csv)).sort_values("mean_cv_ap", ascending=True).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8.6, 4.8), dpi=300)
    y = np.arange(len(df))
    colors = [
        "#0f766e" if "C=0.3" in m else ("#c27820" if "GradientBoosting (tuned" in m else ("#94a3b8" if "Dummy" in m else "#64748b"))
        for m in df["model"]
    ]
    ax.barh(y, df["mean_cv_ap"], xerr=df["sd_cv_ap"], height=0.62, color=colors, error_kw=dict(ecolor="#1e293b", lw=1.1, capsize=3))
    ax.set_yticks(y)
    ax.set_yticklabels(df["model"], fontsize=8.5)
    ax.set_xlim(0.0, 1.05)
    ax.set_xlabel("Mean 5-Fold CV Average Precision (AP; scale 0–1)")
    ax.set_title(
        "5-Fold Stratified CV Comparison Across 10 Configurations\n(Development Set, n = 3,539)",
        fontsize=10.5,
    )
    ax.grid(axis="x", alpha=0.2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for i, r in df.iterrows():
        ax.text(r["mean_cv_ap"] + r["sd_cv_ap"] + 0.012, i, f"{r['mean_cv_ap']:.4f} ± {r['sd_cv_ap']:.4f}", va="center", ha="left", fontsize=7.8)
    plt.tight_layout()
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def plot_pr_and_roc_curves(oof_preds_csv: Path, out_path: Path) -> Path:
    df = pd.read_csv(_require(oof_preds_csv))
    y_true = df["y_true"].to_numpy()
    prob_cols = [c for c in df.columns if c.startswith("prob_")]
    palette = ["#0f766e", "#c27820", "#2563eb", "#7c3aed", "#64748b"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.3), dpi=300)
    prev = float(y_true.mean())
    ax1.axhline(prev, color="#94a3b8", linestyle="--", lw=1.2, label=f"Dummy baseline (AP={prev:.4f})")
    ax2.plot([0, 1], [0, 1], color="#94a3b8", linestyle="--", lw=1.2, label="Random (AUC=0.5000)")

    for idx, col in enumerate(prob_cols):
        name = col.replace("prob_", "")
        p = df[col].to_numpy()
        prec, rec, _ = precision_recall_curve(y_true, p)
        fpr, tpr, _ = roc_curve(y_true, p)
        ax1.plot(rec, prec, lw=1.6, color=palette[idx % len(palette)], label=name)
        ax2.plot(fpr, tpr, lw=1.6, color=palette[idx % len(palette)], label=name)

    ax1.set_title("OOF Precision-Recall Curves (Dev n = 3,539)")
    ax1.set_xlabel("Recall"); ax1.set_ylabel("Precision"); ax1.set_xlim(0, 1); ax1.set_ylim(0, 1.02)
    ax1.grid(alpha=0.2); ax1.legend(fontsize=7.5, loc="lower left")

    ax2.set_title("OOF ROC Curves (Dev n = 3,539)")
    ax2.set_xlabel("False Positive Rate"); ax2.set_ylabel("True Positive Rate"); ax2.set_xlim(0, 1); ax2.set_ylim(0, 1.02)
    ax2.grid(alpha=0.2); ax2.legend(fontsize=7.5, loc="lower right")

    for ax in (ax1, ax2):
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
    plt.tight_layout()
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def plot_confusion_matrix(test_csv: Path, out_path: Path) -> Path:
    df = pd.read_csv(_require(test_csv))
    row = df[df["model"].str.contains("C=0.3")].iloc[0]
    cm = np.array([[int(row["tn"]), int(row["fp"])], [int(row["fn"]), int(row["tp"])]])
    fig, ax = plt.subplots(figsize=(5.4, 4.4), dpi=300)
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
    ax.set_xticklabels(["Predicted\nNon-Dropout (0)", "Predicted\nDropout (1)"], fontsize=8.8)
    ax.set_yticklabels(["Actual\nNon-Dropout (0)", "Actual\nDropout (1)"], fontsize=8.8)
    ax.set_title(
        f"Confusion Matrix — LogReg (C=0.3) at Threshold 0.50\nHistorical Held-Out (n = {int(row['n'])}; FP from Enrolled = {int(row['fp_from_enrolled'])}/{int(row['fp'])})",
        fontsize=9.2,
    )
    thresh = cm.max() / 2.0
    labels = [["TN", "FP"], ["FN", "TP"]]
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{labels[i][j]}\n{cm[i, j]}", ha="center", va="center",
                    color="white" if cm[i, j] > thresh else "#0f172a", fontsize=11, fontweight="bold")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    plt.tight_layout()
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def plot_subgroup_wilson(sub_csv: Path, out_path: Path) -> Path:
    df = pd.read_csv(_require(sub_csv))
    sub = df[df["evidence_status"].isin(["SCREENING_OK", "INSUFFICIENT_EVIDENCE"])].copy()
    sub["label"] = sub["subgroup_name"] + ": " + sub["subgroup_value"] + " (pos=" + sub["n_positive"].astype(str) + ")"
    fig, ax = plt.subplots(figsize=(9.2, 5.2), dpi=300)
    y = np.arange(len(sub))
    vals = sub["recall"].to_numpy() * 100.0
    elo = vals - sub["recall_ci_lower"].to_numpy() * 100.0
    ehi = sub["recall_ci_upper"].to_numpy() * 100.0 - vals
    cols = ["#c27820" if st == "INSUFFICIENT_EVIDENCE" else "#0f766e" for st in sub["evidence_status"]]
    ax.barh(y, vals, xerr=[elo, ehi], height=0.62, color=cols, error_kw=dict(ecolor="#0f172a", lw=1.1, capsize=3))
    ax.set_yticks(y); ax.set_yticklabels(sub["label"], fontsize=8.3); ax.invert_yaxis()
    ax.set_xlim(0, 108)
    ax.set_xlabel("Recall (%) with 95% Wilson Confidence Interval (threshold = 0.50)")
    ax.set_title("Subgroup Recall Audit — LogReg (C=0.3) on Historical Held-Out (n = 885)\n(Orange = INSUFFICIENT_EVIDENCE, n_positive < 30)")
    ax.grid(axis="x", alpha=0.2)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    for i, (v, hi) in enumerate(zip(vals, sub["recall_ci_upper"].to_numpy() * 100.0)):
        ax.text(hi + 1.5, i, f"{v:.1f}%", va="center", ha="left", fontsize=8.0, fontweight="bold")
    plt.tight_layout()
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def generate_all_figures() -> list[Path]:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    return [
        plot_target_distribution(TABLES_DIR / "target_distribution.csv", FIGURES_DIR / "fig01_target_distribution.png"),
        plot_cv_model_comparison(TABLES_DIR / "cv_model_comparison.csv", FIGURES_DIR / "fig02_cv_model_comparison.png"),
        plot_pr_and_roc_curves(TABLES_DIR / "oof_predictions_dev.csv", FIGURES_DIR / "fig03_pr_and_roc_curves.png"),
        plot_confusion_matrix(TABLES_DIR / "historical_test_evaluation.csv", FIGURES_DIR / "fig04_confusion_matrix_historical_test.png"),
        plot_subgroup_wilson(TABLES_DIR / "subgroup_evaluation.csv", FIGURES_DIR / "fig05_subgroup_wilson_ci.png"),
    ]
