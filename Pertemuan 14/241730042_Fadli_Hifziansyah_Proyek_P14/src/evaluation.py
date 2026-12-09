"""Evaluasi metrik biner, cross-validation adil, pengukuran waktu berulang, error analysis, subgroup, dan sensitivitas."""
from __future__ import annotations

import math
import time
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold

from .config import CV_N_SPLITS, REPEATED_TIMING_RUNS, SEED, TARGET_COL, THRESHOLD_DEFAULT
from .data_loader import create_no_enrolled_split
from .models import build_decision_tree_nested_cv, get_base_candidates


def wilson_interval(
    success: int,
    total: int,
    z: float = 1.959963984540054,
) -> tuple[float, float]:
    """Menghitung 95% Wilson confidence interval untuk proporsi biner (menangani denominator <= 0)."""
    if total <= 0:
        return float("nan"), float("nan")
    p = success / total
    z2 = z * z
    denominator = 1.0 + z2 / total
    center = (p + z2 / (2.0 * total)) / denominator
    margin = z * math.sqrt(max(0.0, p * (1.0 - p) / total + z2 / (4.0 * (total ** 2)))) / denominator
    return max(0.0, center - margin), min(1.0, center + margin)


def compute_binary_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = THRESHOLD_DEFAULT,
) -> dict[str, Any]:
    """Menghitung metrik klasifikasi biner presisi penuh."""
    y_pred = (y_prob >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    has_both = len(np.unique(y_true)) == 2
    ap = float(average_precision_score(y_true, y_prob)) if np.any(y_true == 1) else float("nan")
    roc_auc = float(roc_auc_score(y_true, y_prob)) if has_both else float("nan")
    specificity = float(tn / (tn + fp)) if (tn + fp) > 0 else float("nan")
    fpr = float(fp / (fp + tn)) if (fp + tn) > 0 else float("nan")

    return {
        "ap": ap,
        "roc_auc": roc_auc,
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "specificity": specificity,
        "fpr": fpr,
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)) if has_both else float("nan"),
        "brier": float(brier_score_loss(y_true, y_prob)),
        "tp": int(tp),
        "fp": int(fp),
        "tn": int(tn),
        "fn": int(fn),
        "n": int(len(y_true)),
    }


def manual_verify_confusion_metrics(tp: int, fp: int, tn: int, fn: int) -> dict[str, Any]:
    """Menghitung ulang Precision, Recall, Specificity, Accuracy, dan F1 langsung dari TP/FP/TN/FN."""
    total = tp + fp + tn + fn
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    acc = (tp + tn) / total if total > 0 else 0.0
    f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
    return {
        "counts": {"tp": tp, "fp": fp, "tn": tn, "fn": fn, "total": total},
        "formulas": {
            "precision": f"{tp} / ({tp} + {fp}) = {prec:.10f}",
            "recall": f"{tp} / ({tp} + {fn}) = {rec:.10f}",
            "specificity": f"{tn} / ({tn} + {fp}) = {spec:.10f}",
            "accuracy": f"({tp} + {tn}) / {total} = {acc:.10f}",
            "f1": f"2 * {prec:.6f} * {rec:.6f} / ({prec:.6f} + {rec:.6f}) = {f1:.10f}",
        },
        "values": {
            "precision": float(prec),
            "recall": float(rec),
            "specificity": float(spec),
            "accuracy": float(acc),
            "f1": float(f1),
        },
    }


def _describe_fitted_config(est: Any) -> str:
    """Meringkas konfigurasi model yang terpasang untuk log per-fold."""
    if hasattr(est, "best_params_"):
        inner_cv = getattr(est, "cv", None)
        n_in = getattr(inner_cv, "n_splits", "?")
        return f"NestedCV(inner={n_in}-fold): {dict(est.best_params_)}"
    if hasattr(est, "named_steps") and "classifier" in est.named_steps:
        clf = est.named_steps["classifier"]
        cls_name = type(clf).__name__
        if cls_name == "DummyClassifier":
            return f"strategy={clf.strategy}, random_state={clf.random_state}"
        if cls_name == "LogisticRegression":
            return f"C={clf.C}, solver={clf.solver}, max_iter={clf.max_iter}"
        if cls_name == "DecisionTreeClassifier":
            return f"max_depth={clf.max_depth}, min_samples_leaf={clf.min_samples_leaf}, random_state={clf.random_state}"
        if cls_name == "MLPClassifier":
            return (
                f"hidden={clf.hidden_layer_sizes}, act={clf.activation}, alpha={clf.alpha}, "
                f"early_stopping={clf.early_stopping}, best_n_iter={getattr(clf, 'n_iter_', '-')}, random_state={clf.random_state}"
            )
        return str(clf)
    return type(est).__name__


def evaluate_models_cv(
    models_dict: dict[str, Any],
    X_dev: pd.DataFrame,
    y_dev: np.ndarray,
    cv: StratifiedKFold,
    threshold: float = THRESHOLD_DEFAULT,
    interpretability_notes: dict[str, str] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Membandingkan seluruh model pada fold, fitur, preprocessor, dan metrik yang identik."""
    splits = list(cv.split(X_dev, y_dev))
    fold_rows: list[dict[str, Any]] = []

    for model_name, pipe in models_dict.items():
        for fold_idx, (tr_idx, va_idx) in enumerate(splits, start=1):
            est = clone(pipe)
            X_tr_f, y_tr_f = X_dev.iloc[tr_idx], y_dev[tr_idx]
            X_va_f, y_va_f = X_dev.iloc[va_idx], y_dev[va_idx]

            t0_fit = time.perf_counter()
            est.fit(X_tr_f, y_tr_f)
            fit_time = time.perf_counter() - t0_fit

            t0_pred = time.perf_counter()
            prob_va = est.predict_proba(X_va_f)[:, 1]
            pred_time = time.perf_counter() - t0_pred

            prob_tr = est.predict_proba(X_tr_f)[:, 1]
            m_tr = compute_binary_metrics(y_tr_f, prob_tr, threshold)
            m_va = compute_binary_metrics(y_va_f, prob_va, threshold)

            inner_scheme = "Tidak ada (parameter tetap)"
            inner_best_ap = float("nan")
            refit_sec = float(fit_time)
            tune_sec = 0.0
            if hasattr(est, "best_params_"):
                n_in = getattr(getattr(est, "cv", None), "n_splits", "?")
                inner_scheme = f"StratifiedKFold(n_splits={n_in}, shuffle=True, random_state=42)"
                inner_best_ap = float(getattr(est, "best_score_", float("nan")))
                refit_sec = float(getattr(est, "refit_time_", float(fit_time)))
                tune_sec = max(0.0, float(fit_time) - refit_sec)

            fold_rows.append({
                "model": model_name,
                "fold": fold_idx,
                "konfigurasi": _describe_fitted_config(est),
                "inner_cv_scheme": inner_scheme,
                "inner_best_score_ap": inner_best_ap,
                "n_train": len(tr_idx),
                "n_val": len(va_idx),
                "train_ap": m_tr["ap"],
                "val_ap": m_va["ap"],
                "gap_train_val_ap": m_tr["ap"] - m_va["ap"],
                "val_roc_auc": m_va["roc_auc"],
                "val_precision": m_va["precision"],
                "val_recall": m_va["recall"],
                "val_specificity": m_va["specificity"],
                "val_f1": m_va["f1"],
                "val_accuracy": m_va["accuracy"],
                "val_balanced_accuracy": m_va["balanced_accuracy"],
                "val_brier": m_va["brier"],
                "tuning_time_sec": tune_sec,
                "refit_time_sec": refit_sec,
                "fit_time_sec": float(fit_time),
                "predict_time_sec": float(pred_time),
            })

    df_folds = pd.DataFrame(fold_rows)
    notes = interpretability_notes or {}
    summary_rows: list[dict[str, Any]] = []

    for model_name in models_dict.keys():
        sub = df_folds[df_folds["model"] == model_name]
        summary_rows.append({
            "model": model_name,
            "mean_train_ap": float(sub["train_ap"].mean()),
            "mean_cv_ap": float(sub["val_ap"].mean()),
            "sd_cv_ap": float(sub["val_ap"].std(ddof=1)),
            "gap_train_cv_ap": float(sub["gap_train_val_ap"].mean()),
            "mean_cv_roc_auc": float(sub["val_roc_auc"].mean()),
            "sd_cv_roc_auc": float(sub["val_roc_auc"].std(ddof=1)),
            "mean_cv_f1": float(sub["val_f1"].mean()),
            "sd_cv_f1": float(sub["val_f1"].std(ddof=1)),
            "mean_cv_recall": float(sub["val_recall"].mean()),
            "mean_cv_precision": float(sub["val_precision"].mean()),
            "mean_cv_specificity": float(sub["val_specificity"].mean()),
            "mean_cv_accuracy": float(sub["val_accuracy"].mean()),
            "mean_cv_balanced_acc": float(sub["val_balanced_accuracy"].mean()),
            "mean_cv_brier": float(sub["val_brier"].mean()),
            "sd_cv_brier": float(sub["val_brier"].std(ddof=1)),
            "mean_fit_time_sec": float(sub["fit_time_sec"].mean()),
            "sd_fit_time_sec": float(sub["fit_time_sec"].std(ddof=1)),
            "mean_predict_time_sec": float(sub["predict_time_sec"].mean()),
            "interpretability": notes.get(model_name, "-"),
        })

    df_summary = pd.DataFrame(summary_rows)
    return df_folds, df_summary


def benchmark_repeated_timing(
    models_dict: dict[str, Any],
    X_fit: pd.DataFrame,
    y_fit: np.ndarray,
    X_pred: pd.DataFrame,
    n_repeats: int = REPEATED_TIMING_RUNS,
) -> pd.DataFrame:
    """Mengukur waktu fit dan prediksi sebanyak n_repeats kali untuk melaporkan median, mean, dan SD."""
    rows = []
    for model_name, pipe in models_dict.items():
        fit_times = []
        pred_times = []
        for _ in range(n_repeats):
            est = clone(pipe)
            t0 = time.perf_counter()
            est.fit(X_fit, y_fit)
            fit_times.append(time.perf_counter() - t0)

            t1 = time.perf_counter()
            _ = est.predict_proba(X_pred)[:, 1]
            pred_times.append(time.perf_counter() - t1)

        rows.append({
            "model": model_name,
            "n_repeats": n_repeats,
            "fit_median_sec": float(np.median(fit_times)),
            "fit_mean_sec": float(np.mean(fit_times)),
            "fit_sd_sec": float(np.std(fit_times, ddof=1)) if n_repeats > 1 else 0.0,
            "fit_min_sec": float(np.min(fit_times)),
            "fit_max_sec": float(np.max(fit_times)),
            "predict_median_sec": float(np.median(pred_times)),
            "predict_mean_sec": float(np.mean(pred_times)),
        })
    return pd.DataFrame(rows)


def extract_error_analysis_cases(
    df_test: pd.DataFrame,
    y_test: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = THRESHOLD_DEFAULT,
) -> pd.DataFrame:
    """Memilih 4 kasus kesalahan atau perbatasan nyata dari Test Set tanpa data fiktif."""
    work = df_test.copy()
    work["test_row_idx"] = np.arange(len(work))
    work["label_dropout"] = y_test
    work["prob_dropout"] = y_prob
    work["pred_dropout"] = (y_prob >= threshold).astype(int)
    work["abs_margin_050"] = np.abs(work["prob_dropout"] - threshold)

    selected_specs: list[tuple[str, pd.Series, str, str, str, str]] = []

    fn_pool = work[(work["label_dropout"] == 1) & (work["pred_dropout"] == 0)].sort_values("prob_dropout", ascending=True)
    if not fn_pool.empty:
        selected_specs.append((
            "1. False Negative Keyakinan Tinggi (Aktual: Dropout)",
            fn_pool.iloc[0],
            "Skor capaian Semester 1 baik membuat model linier menilai risiko rendah, padahal status akhir Dropout.",
            "Cakupan waktu fitur (hanya sampai akhir Semester 1) dan keterbatasan fitur non-akademik.",
            "Uji fitur perubahan nilai antar-evaluasi atau model dengan data Semester 2 pada kohort lanjutan.",
            "Mahasiswa berisiko yang tampak aman di Semester 1 luput dari pendampingan dini hingga putus studi.",
        ))

    fp_enr_pool = work[(work[TARGET_COL] == "Enrolled") & (work["pred_dropout"] == 1)].sort_values("prob_dropout", ascending=False)
    if not fp_enr_pool.empty:
        selected_specs.append((
            "2. False Positive Keyakinan Tinggi pada Enrolled (Aktual: Enrolled -> 0)",
            fp_enr_pool.iloc[0],
            "Capaian Semester 1 sangat rendah menyerupai pola Dropout, tetapi status masih Enrolled saat pengumpulan data selesai.",
            "Definisi target biner dan sensor kanan (right-censoring pada kelas Enrolled).",
            "Pertahankan pelaporan analisis sensitivitas Dropout vs Graduate tanpa menggabung Enrolled.",
            "Menyita kuota konseling pada mahasiswa yang bertahan aktif dan menimbulkan salah tafsir tingkat alarm palsu.",
        ))

    fp_grad_pool = work[(work[TARGET_COL] == "Graduate") & (work["pred_dropout"] == 1)].sort_values("prob_dropout", ascending=False)
    if not fp_grad_pool.empty:
        selected_specs.append((
            "3. False Positive pada Graduate (Aktual: Graduate -> 0)",
            fp_grad_pool.iloc[0],
            "Kesulitan awal di Semester 1 terdeteksi berisiko tinggi oleh model, namun mahasiswa berhasil bangkit hingga lulus.",
            "Keterbatasan observasi tunggal akhir Semester 1 yang belum menangkap pemulihan di semester berikutnya.",
            "Tambahkan intervensi konseling bersifat suportif alih-alih pelabelan kaku saat skor tinggi muncul.",
            "Berisiko memberi stigma atau perlakuan administratif keliru terhadap mahasiswa yang sebenarnya mampu pulih dan lulus.",
        ))

    border_pool = work.sort_values("abs_margin_050", ascending=True)
    if not border_pool.empty:
        selected_specs.append((
            "4. Kasus Perbatasan Dekat Ambang (Threshold 0,50)",
            border_pool.iloc[0],
            "Sebagian fitur mengarah ke risiko dan sebagian fitur lain melindungi sehingga probabilitas jatuh dekat 0,50.",
            "Batas keputusan ambang biner 0,50 sensitif terhadap fluktuasi kecil pada kasus perbatasan.",
            "Sajikan skor probabilitas kontinu serta tinjauan manusia di zona ketidakpastian (misalnya 0,40-0,60).",
            "Perubahan status prioritas dapat bergeser drastis hanya karena selisih probabilitas sangat kecil jika memakai cut-off kaku.",
        ))

    rows = []
    for label_kasus, row, penyebab, kategori, usulan, risiko in selected_specs:
        r_idx = int(row["test_row_idx"])
        rows.append({
            "contoh_atau_segmen": f"{label_kasus} [Indeks Test #{r_idx}]",
            "sumber_prediksi": "Test Set (n=885, LogReg C=0.3)",
            "bukti": (
                f"[FAKTA] Target={row[TARGET_COL]} (label={int(row['label_dropout'])}); "
                f"SKS_ambil_S1={int(row['Curricular units 1st sem (enrolled)'])}; "
                f"SKS_lulus_S1={int(row['Curricular units 1st sem (approved)'])}; "
                f"Nilai_S1={row['Curricular units 1st sem (grade)']:.2f}; "
                f"Nilai_masuk={row['Admission grade']:.1f}; "
                f"P(Dropout)={row['prob_dropout']:.4f} (Pred={int(row['pred_dropout'])})."
            ),
            "kemungkinan_penyebab": f"[INTERPRETASI] {penyebab}",
            "kategori_masalah": kategori,
            "usulan_uji": usulan,
            "risiko_jika_diabaikan": risiko,
        })
    return pd.DataFrame(rows)


def evaluate_subgroups(
    df_test: pd.DataFrame,
    y_test: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = THRESHOLD_DEFAULT,
) -> pd.DataFrame:
    """Mengaudit performa subkelompok Test Set lengkap dengan denominator dan 95% Wilson confidence interval."""
    work = df_test.copy()
    work["label_dropout"] = y_test
    work["prob_dropout"] = y_prob
    work["pred_dropout"] = (y_prob >= threshold).astype(int)
    work["age_group"] = pd.cut(work["Age at enrollment"], bins=[0, 20, 25, 100], labels=["<=20 tahun", "21-25 tahun", ">25 tahun"])

    gender_map = {"0": "0 (Perempuan)", "1": "1 (Laki-laki)"}
    yesno_map = {"0": "0 (Tidak)", "1": "1 (Ya)"}
    subgroup_defs: list[tuple[str, pd.Series]] = [
        ("Gender", work["Gender"].astype(str).map(gender_map)),
        ("Scholarship holder", work["Scholarship holder"].astype(str).map(yesno_map)),
        ("Kelompok Usia", work["age_group"].astype(str)),
        ("Displaced", work["Displaced"].astype(str).map(yesno_map)),
        ("Internasional", work["International"].astype(str).map(yesno_map)),
    ]

    rows = []
    for group_var, group_series in subgroup_defs:
        for group_val in sorted(group_series.unique()):
            mask = (group_series == group_val).to_numpy()
            sub_y = y_test[mask]
            sub_p = y_prob[mask]
            m = compute_binary_metrics(sub_y, sub_p, threshold)
            n_tot = int(mask.sum())
            n_pos = int((sub_y == 1).sum())
            n_neg = int((sub_y == 0).sum())

            rec_lo, rec_hi = wilson_interval(m["tp"], m["tp"] + m["fn"])
            fpr_lo, fpr_hi = wilson_interval(m["fp"], m["fp"] + m["tn"])

            alasan_kurang = []
            if n_tot < 50:
                alasan_kurang.append(f"n_total={n_tot} < 50")
            if n_pos < 30:
                alasan_kurang.append(f"n_positive={n_pos} < 30 (denominator Recall kecil)")
            if n_neg < 30:
                alasan_kurang.append(f"n_negative={n_neg} < 30 (denominator Specificity/FPR kecil)")

            if alasan_kurang:
                ev_status = "INSUFFICIENT_EVIDENCE"
                catatan_denom = "; ".join(alasan_kurang) + " (periksa Wilson 95% CI)."
            else:
                ev_status = "SCREENING_OK"
                catatan_denom = (
                    f"Memenuhi kriteria operasional awal proyek (n_total={n_tot}>=50, n_pos={n_pos}>=30, n_neg={n_neg}>=30); "
                    "bukan bukti presisi statistik mutlak (lihat Wilson 95% CI)."
                )

            rows.append({
                "subgroup_name": group_var,
                "subgroup_value": group_val,
                "n_total": n_tot,
                "n_positive": n_pos,
                "n_negative": n_neg,
                "support": n_tot,
                "TP": m["tp"],
                "FP": m["fp"],
                "TN": m["tn"],
                "FN": m["fn"],
                "prevalensi_dropout": float(sub_y.mean()),
                "ap": m["ap"],
                "roc_auc": m["roc_auc"],
                "precision": m["precision"],
                "recall": m["recall"],
                "recall_ci_lower": rec_lo,
                "recall_ci_upper": rec_hi,
                "specificity": m["specificity"],
                "fpr": m["fpr"],
                "fpr_ci_lower": fpr_lo,
                "fpr_ci_upper": fpr_hi,
                "f1": m["f1"],
                "brier": m["brier"],
                "evidence_status": ev_status,
                "catatan_denominator": catatan_denom,
            })

    # Rincian terpisah berdasarkan status asli 3 kelas (Dropout, Enrolled, Graduate)
    for t_cls in ["Dropout", "Enrolled", "Graduate"]:
        mask = (work[TARGET_COL] == t_cls).to_numpy()
        n_tot = int(mask.sum())
        n_pos = n_tot if t_cls == "Dropout" else 0
        n_neg = 0 if t_cls == "Dropout" else n_tot
        pred_pos = int(work.loc[mask, "pred_dropout"].sum())
        pred_neg = n_tot - pred_pos

        rec_val = float(pred_pos / n_tot) if (t_cls == "Dropout" and n_tot > 0) else float("nan")
        rec_lo, rec_hi = wilson_interval(pred_pos, n_tot) if t_cls == "Dropout" else (float("nan"), float("nan"))
        fpr_val = float(pred_pos / n_tot) if (t_cls != "Dropout" and n_tot > 0) else float("nan")
        fpr_lo, fpr_hi = wilson_interval(pred_pos, n_tot) if t_cls != "Dropout" else (float("nan"), float("nan"))
        spec_val = float(pred_neg / n_tot) if (t_cls != "Dropout" and n_tot > 0) else float("nan")

        rows.append({
            "subgroup_name": "Status Asli Target (Audit Enrolled/Right-Censoring)",
            "subgroup_value": t_cls,
            "n_total": n_tot,
            "n_positive": n_pos,
            "n_negative": n_neg,
            "support": n_tot,
            "TP": pred_pos if t_cls == "Dropout" else 0,
            "FP": pred_pos if t_cls != "Dropout" else 0,
            "TN": pred_neg if t_cls != "Dropout" else 0,
            "FN": pred_neg if t_cls == "Dropout" else 0,
            "prevalensi_dropout": float(y_test[mask].mean()),
            "ap": float("nan"),
            "roc_auc": float("nan"),
            "precision": float("nan"),
            "recall": rec_val,
            "recall_ci_lower": rec_lo,
            "recall_ci_upper": rec_hi,
            "specificity": spec_val,
            "fpr": fpr_val,
            "fpr_ci_lower": fpr_lo,
            "fpr_ci_upper": fpr_hi,
            "f1": float("nan"),
            "brier": float(np.mean((work.loc[mask, "prob_dropout"] - y_test[mask]) ** 2)),
            "evidence_status": "SINGLE_CLASS_AUDIT",
            "catatan_denominator": f"Audit kelas tunggal: hanya memuat kelas {'positif (n_positive=' + str(n_pos) + ')' if t_cls == 'Dropout' else 'negatif (n_negative=' + str(n_neg) + ')'}.",
        })

    return pd.DataFrame(rows)


def run_enrolled_exclusion_sensitivity(
    df: pd.DataFrame,
    seed: int = SEED,
    inner_splits: int = 3,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Analisis sensitivitas eksploratif Dropout vs Graduate dengan Nested CV sejati pada subset Dev terkunci."""
    split_sub = create_no_enrolled_split(df, seed=seed)
    X_dev_s, y_dev_s = split_sub["X_dev"], split_sub["y_dev"]
    X_test_s, y_test_s = split_sub["X_test"], split_sub["y_test"]

    cands = get_base_candidates(seed=seed)
    models_sens = {
        "DummyClassifier (prior)": cands["DummyClassifier (prior)"],
        "LogisticRegression (C=0.3, P12)": cands["LogisticRegression (C=0.3, P12)"],
        "DecisionTree (tuned Nested-CV)": build_decision_tree_nested_cv(seed=seed, inner_splits=inner_splits),
        "MLPClassifier ((32,) ReLU, ES)": cands["MLPClassifier ((32,) ReLU, ES)"],
    }

    cv_sub = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=seed)
    df_folds_sub, df_cv_sub = evaluate_models_cv(models_sens, X_dev_s, y_dev_s, cv_sub)
    df_folds_sub.insert(0, "analisis", "Sensitivitas Eksploratif Tanpa Enrolled (Subset Dev n=2.904)")

    rows = []
    for model_name, pipe in models_sens.items():
        est = clone(pipe)
        est.fit(X_dev_s, y_dev_s)
        prob_t = est.predict_proba(X_test_s)[:, 1]
        m_t = compute_binary_metrics(y_test_s, prob_t)
        cv_row = df_cv_sub[df_cv_sub["model"] == model_name].iloc[0]
        rows.append({
            "jenis_analisis": "Analisis sensitivitas eksploratif terhadap definisi populasi target (bukan blind test independen)",
            "skema_populasi": "Subset Dev/Test terkunci tanpa Enrolled (Dropout vs Graduate)",
            "tanpa_overlap_dev_test_utama": True,
            "n_total": int(len(X_dev_s) + len(X_test_s)),
            "n_dev": int(len(X_dev_s)),
            "n_test": int(len(X_test_s)),
            "prevalensi_dropout_dev": float(y_dev_s.mean()),
            "model": model_name,
            "mean_train_ap": float(cv_row["mean_train_ap"]),
            "mean_cv_ap": float(cv_row["mean_cv_ap"]),
            "sd_cv_ap": float(cv_row["sd_cv_ap"]),
            "mean_cv_roc_auc": float(cv_row["mean_cv_roc_auc"]),
            "sd_cv_roc_auc": float(cv_row["sd_cv_roc_auc"]),
            "mean_cv_precision": float(cv_row["mean_cv_precision"]),
            "mean_cv_recall": float(cv_row["mean_cv_recall"]),
            "mean_cv_f1": float(cv_row["mean_cv_f1"]),
            "mean_cv_brier": float(cv_row["mean_cv_brier"]),
            "mean_fit_time_sec": float(cv_row["mean_fit_time_sec"]),
            "test_ap_eksploratif": m_t["ap"],
            "test_roc_auc_eksploratif": m_t["roc_auc"],
            "test_precision_eksploratif": m_t["precision"],
            "test_recall_eksploratif": m_t["recall"],
            "test_f1_eksploratif": m_t["f1"],
            "test_brier_eksploratif": m_t["brier"],
            "catatan_eksploratif": (
                "Nested CV (outer 5-fold, inner 3-fold untuk DecisionTree) dijalankan murni pada subset Dev terkunci (n=2.904) "
                "tanpa memakai parameter dari Development Set utama. Hasil uji eksploratif pada subset Test terkunci (n=726) bukan blind test baru dan bukan bukti kausal."
            ),
        })
    return pd.DataFrame(rows), df_folds_sub
