import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from pathlib import Path

WORKSPACE = Path(r"c:\fadli\smt5\mesin-learning")
P14_ROOT = WORKSPACE / "Pertemuan 14" / "241730042_Fadli_Hifziansyah_Proyek_P14"
UAS_OUT = WORKSPACE / "UAS" / "output"
EXP_DIR = UAS_OUT / "experiments"
FIG_DIR = UAS_OUT / "figures"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 9.5,
    "axes.titlesize": 10.0,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.8,
    "ytick.labelsize": 8.8,
    "legend.fontsize": 8.0,
    "axes.linewidth": 0.9,
    "lines.linewidth": 1.6,
    "grid.linewidth": 0.5,
    "savefig.dpi": 300,
})

def fmt_id(val: float, digits: int = 4) -> str:
    return f"{val:.{digits}f}".replace(".", ",")

def comma_formatter(decimals: int = 2):
    return mticker.FuncFormatter(lambda x, _pos: f"{x:.{decimals}f}".replace(".", ","))

cv_sum = pd.read_csv(EXP_DIR / "01_uas_cv_all_models_summary.csv")
timing_df = pd.read_csv(EXP_DIR / "03_uas_repeated_timing_all_models.csv")
sub_df = pd.read_csv(P14_ROOT / "outputs" / "tables" / "09_subgroup_audit_test.csv")

# --- FIX FIGURE 2 ---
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

fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.65), gridspec_kw={"width_ratios": [1.38, 1.0]}, constrained_layout=True)

family_bar_colors = {
    "DummyClassifier (prior)": "#95A5A6",
    "DecisionTree (default)": "#F7DC6F",
    "DecisionTree (tuned Nested-CV)": "#D4AC0D",
    "MLPClassifier ((32,) ReLU, ES)": "#8E44AD",
    "RandomForest (default, n=200)": "#F0B27A",
    "RandomForest (tuned Nested-CV)": "#D35400",
    "GradientBoosting (default)": "#7DCEA0",
    "GradientBoosting (tuned Nested-CV)": "#1E8449",
    "LogisticRegression (C=1.0, default)": "#5DADE2",
    "LogisticRegression (C=0.3, P12)": "#1B4F72",
}

ax0 = axes[0]
y_pos = np.arange(len(cv_sorted))
lbls = [short_labels[m] for m in cv_sorted["model"]]
bar_colors = [family_bar_colors[m] for m in cv_sorted["model"]]
ax0.barh(
    y_pos,
    cv_sorted["mean_cv_ap"],
    xerr=cv_sorted["sd_cv_ap"],
    height=0.62,
    color=bar_colors,
    edgecolor="#1F2937",
    linewidth=0.85,
    capsize=2.5,
    error_kw={"elinewidth": 1.0, "ecolor": "#1F2937"},
    label="Mean CV AP (±1 SD)",
)
ax0.scatter(
    cv_sorted["mean_train_ap"],
    y_pos,
    marker="D",
    s=24,
    facecolor="#FFFFFF",
    edgecolor="#C0392B",
    linewidth=1.25,
    zorder=4,
    label="Mean Train AP",
)
for idx, row in cv_sorted.iterrows():
    right_edge = max(float(row["mean_cv_ap"] + row["sd_cv_ap"]), float(row["mean_train_ap"]))
    ax0.text(
        right_edge + 0.022,
        idx,
        fmt_id(row["mean_cv_ap"], 4),
        va="center",
        ha="left",
        fontsize=7.6,
        fontweight="bold" if "C=0.3" in row["model"] else "normal",
        color="#1B4F72" if "C=0.3" in row["model"] else "#111111",
    )
ax0.set_yticks(y_pos)
ax0.set_yticklabels(lbls, fontsize=8.1)
ax0.set_xlim(0.25, 1.19)
ax0.xaxis.set_major_formatter(comma_formatter(2))
ax0.set_xlabel("Average Precision (AP)")
ax0.set_title("(a) 5-Fold CV vs Train AP (n = 3.539)", fontweight="bold", fontsize=9.5)
ax0.grid(axis="x", linestyle="--", alpha=0.45)
ax0.set_axisbelow(True)
ax0.legend(loc="lower right", frameon=True, fontsize=7.3)

ax1 = axes[1]
rep_map = [
    ("DummyClassifier (prior)", "DummyClassifier (prior)", "Dummy", "x", "#7F8C8D"),
    ("LogisticRegression (C=0.3, P12)", "LogisticRegression (C=0.3, P12)", "LogReg (C=0,3)*", "*", "#1B4F72"),
    ("DecisionTree (tuned Nested-CV)", "DecisionTree (tuned, refit single-fit)", "DT (tuned)", "v", "#D4AC0D"),
    ("RandomForest (tuned Nested-CV)", "RandomForest (tuned, refit single-fit)", "RF (tuned)", "s", "#D35400"),
    ("GradientBoosting (tuned Nested-CV)", "GradientBoosting (tuned, refit single-fit)", "GB (tuned)", "^", "#1E8449"),
    ("MLPClassifier ((32,) ReLU, ES)", "MLPClassifier ((32,) ReLU, ES)", "MLP ((32,))", "o", "#8E44AD"),
]
offsets = {
    "Dummy": (6, -9),
    "LogReg (C=0,3)*": (7, -3),
    "DT (tuned)": (6, 4),
    "MLP ((32,))": (-18, 8),
    "RF (tuned)": (-14, 8),
    "GB (tuned)": (-26, -12),
}
for cv_m, tm_m, disp, mk, fc in rep_map:
    brier_v = float(cv_sum.loc[cv_sum["model"] == cv_m, "mean_cv_brier"].iloc[0])
    fit_med = float(timing_df.loc[timing_df["model"] == tm_m, "fit_median_sec"].iloc[0])
    sz = 95 if mk == "*" else 46
    kw = {"color": fc, "linewidth": 1.5} if mk == "x" else {"facecolor": fc, "edgecolor": "#1F2937", "linewidth": 0.9}
    ax1.scatter(fit_med, brier_v, marker=mk, s=sz, zorder=4, **kw)
    dx, dy = offsets[disp]
    ax1.annotate(
        disp,
        (fit_med, brier_v),
        xytext=(dx, dy),
        textcoords="offset points",
        fontsize=7.6,
        fontweight="bold" if "LogReg" in disp else "normal",
        color="#1B4F72" if "LogReg" in disp else "#111111",
    )
ax1.set_xscale("log")
ax1.set_xlim(0.03, 7.5)
ax1.set_ylim(0.111, 0.233)
ax1.yaxis.set_major_formatter(comma_formatter(3))
ax1.set_xlabel("Median Waktu Fit Tunggal (dtk, log)")
ax1.set_ylabel("Mean CV Brier Score (↓ lebih baik)")
ax1.set_title("(b) Kalibrasi vs Biaya Waktu Fit", fontweight="bold", fontsize=9.5)
ax1.grid(True, which="both", linestyle="--", alpha=0.45)
ax1.set_axisbelow(True)

fig.savefig(FIG_DIR / "fig02_perbandingan_cv_10_model.png", bbox_inches="tight", pad_inches=0.05)
plt.close(fig)

# --- FIX FIGURE 4 ---
demo_sub = sub_df[sub_df["evidence_status"].isin(["SCREENING_OK", "INSUFFICIENT_EVIDENCE"])].copy().reset_index(drop=True)
label_map_name = {
    "Gender": "Gender",
    "Scholarship holder": "Beasiswa",
    "Age group": "Usia",
    "Kelompok Usia": "Usia",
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

fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.55), sharey=True, constrained_layout=True)
y_idx = np.arange(len(demo_sub))

for ax, col_m, ci_l, ci_u, title_p, x_lbl, ok_col in [
    (axes[0], "recall", "recall_ci_lower", "recall_ci_upper", "(a) Recall (95% Wilson CI)", "Recall (TP / [TP + FN])", "#2E86C1"),
    (axes[1], "fpr", "fpr_ci_lower", "fpr_ci_upper", "(b) FPR (95% Wilson CI)", "False Positive Rate (FP / [FP + TN])", "#CB4335"),
]:
    vals = demo_sub[col_m].to_numpy(dtype=float)
    err_low = np.maximum(0.0, vals - demo_sub[ci_l].to_numpy(dtype=float))
    err_high = np.maximum(0.0, demo_sub[ci_u].to_numpy(dtype=float) - vals)
    cols = ["#F5CBA7" if st == "INSUFFICIENT_EVIDENCE" else ok_col for st in demo_sub["evidence_status"]]
    bars = ax.barh(
        y_idx,
        vals,
        xerr=[err_low, err_high],
        height=0.60,
        color=cols,
        edgecolor="#1F2937",
        linewidth=0.85,
        capsize=2.5,
        error_kw={"elinewidth": 1.0, "ecolor": "#1F2937"},
    )
    for b, st in zip(bars, demo_sub["evidence_status"]):
        if st == "INSUFFICIENT_EVIDENCE":
            b.set_hatch("//")
    ax.xaxis.set_major_formatter(comma_formatter(2))
    ax.set_xlabel(x_lbl, fontsize=8.8)
    ax.set_title(title_p, fontweight="bold", fontsize=9.4)
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)

axes[0].set_xlim(0.0, 1.02)
axes[1].set_xlim(0.0, 0.35)
axes[0].set_yticks(y_idx)
axes[0].set_yticklabels(demo_sub["disp_label"], fontsize=8.0)
fig.text(
    0.01,
    -0.025,
    "Keterangan: * = INSUFFICIENT_EVIDENCE (n_total < 50 atau n_positive < 30 atau n_negative < 30; warna krem berarsir).",
    fontsize=7.6,
    style="italic",
)

fig.savefig(FIG_DIR / "fig04_audit_subkelompok_wilson_ci.png", bbox_inches="tight", pad_inches=0.05)
plt.close(fig)
print("Re-rendered Figure 2 and Figure 4 cleanly!")
