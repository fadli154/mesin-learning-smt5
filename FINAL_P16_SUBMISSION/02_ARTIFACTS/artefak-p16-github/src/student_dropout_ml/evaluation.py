"""Evaluasi adil, benchmark waktu Dev-only, kalibrasi OOF, interpretabilitas koefisien, audit subkelompok, dan sensitivitas."""
from __future__ import annotations

import math
import time
import warnings
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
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
from sklearn.model_selection import StratifiedKFold, train_test_split

from .config import (
    BINARY_FEATURES,
    CV_N_SPLITS,
    NUMERIC_FEATURES,
    REPEATED_TIMING_RUNS,
    SEED,
    TARGET_COL,
    THRESHOLD_DEFAULT,
)


def wilson_interval(success: int, total: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Menghitung selang kepercayaan Wilson 95% untuk proporsi biner."""
    if total <= 0:
        return float("nan"), float("nan")
    p = success / total
    z2 = z * z
    denom = 1.0 + z2 / total
    center = (p + z2 / (2.0 * total)) / denom
    margin = z * math.sqrt(max(0.0, p * (1.0 - p) / total + z2 / (4.0 * (total ** 2)))) / denom
    return max(0.0, center - margin), min(1.0, center + margin)


def compute_binary_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = THRESHOLD_DEFAULT,
) -> dict[str, Any]:
    """Menghitung metrik klasifikasi biner pada presisi floating-point penuh."""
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


def manual_verify_confusion_metrics(tp: int, fp: int, tn: int, fn: int) -> dict[str, float]:
    """Menghitung ulang Precision, Recall, Specificity, Accuracy, dan F1 langsung dari TP/FP/TN/FN."""
    total = tp + fp + tn + fn
    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    spec = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    acc = (tp + tn) / total if total > 0 else 0.0
    f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
    return {
        "precision": float(prec),
        "recall": float(rec),
        "specificity": float(spec),
        "accuracy": float(acc),
        "f1": float(f1),
    }


def _describe_fitted_config(est: Any) -> str:
    if hasattr(est, "best_params_"):
        n_in = getattr(getattr(est, "cv", None), "n_splits", "?")
        return f"NestedCV(inner={n_in}-fold): {dict(est.best_params_)}"
    if hasattr(est, "named_steps") and "classifier" in est.named_steps:
        clf = est.named_steps["classifier"]
        return repr(clf).replace("\n", " ")
    return type(est).__name__


def evaluate_models_cv(
    models_dict: dict[str, Any],
    X_dev: pd.DataFrame,
    y_dev: np.ndarray,
    cv: StratifiedKFold,
    threshold: float = THRESHOLD_DEFAULT,
    collect_oof_for: set[str] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, np.ndarray]]:
    """Membandingkan kandidat model di atas lipatan CV yang identik dan opsional menyimpan prediksi out-of-fold."""
    splits = list(cv.split(X_dev, y_dev))
    fold_rows: list[dict[str, Any]] = []
    oof_probs: dict[str, np.ndarray] = {}
    if collect_oof_for:
        for m in collect_oof_for:
            oof_probs[m] = np.full(len(y_dev), np.nan, dtype=float)

    for model_name, pipe in models_dict.items():
        for fold_idx, (tr_idx, va_idx) in enumerate(splits, start=1):
            est = clone(pipe)
            X_tr_f, y_tr_f = X_dev.iloc[tr_idx], y_dev[tr_idx]
            X_va_f, y_va_f = X_dev.iloc[va_idx], y_dev[va_idx]

            t0_fit = time.perf_counter()
            with warnings.catch_warnings(record=True) as caught_warnings:
                warnings.simplefilter("always", ConvergenceWarning)
                est.fit(X_tr_f, y_tr_f)
            fit_time = time.perf_counter() - t0_fit
            conv_msgs = [str(w.message) for w in caught_warnings if issubclass(w.category, ConvergenceWarning)]
            for w in caught_warnings:
                if not issubclass(w.category, ConvergenceWarning):
                    warnings.warn(w.message, w.category)

            t0_pred = time.perf_counter()
            prob_va = est.predict_proba(X_va_f)[:, 1]
            pred_time = time.perf_counter() - t0_pred

            if collect_oof_for and model_name in collect_oof_for:
                oof_probs[model_name][va_idx] = prob_va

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
                "convergence_warning_count": len(conv_msgs),
                "convergence_warning_sample": conv_msgs[0] if conv_msgs else "",
            })

    df_folds = pd.DataFrame(fold_rows)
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
        })
    return df_folds, pd.DataFrame(summary_rows), oof_probs


def benchmark_repeated_timing_dev_only(
    models_dict: dict[str, Any],
    X_dev: pd.DataFrame,
    y_dev: np.ndarray,
    n_repeats: int = REPEATED_TIMING_RUNS,
    seed: int = SEED,
) -> pd.DataFrame:
    """Mengukur waktu single-fit & prediksi murni di dalam Development Set (sub-split 80/20, NOL akses Test Set)."""
    X_fit, X_pred, y_fit, _ = train_test_split(
        X_dev, y_dev, test_size=0.20, stratify=y_dev, random_state=seed
    )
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
            "n_fit_dev": int(len(X_fit)),
            "n_pred_dev": int(len(X_pred)),
            "n_repeats": int(n_repeats),
            "fit_median_sec": float(np.median(fit_times)),
            "fit_mean_sec": float(np.mean(fit_times)),
            "fit_sd_sec": float(np.std(fit_times, ddof=1)) if n_repeats > 1 else 0.0,
            "fit_min_sec": float(np.min(fit_times)),
            "fit_max_sec": float(np.max(fit_times)),
            "predict_median_sec": float(np.median(pred_times)),
            "predict_mean_sec": float(np.mean(pred_times)),
        })
    return pd.DataFrame(rows)


def compute_oof_calibration(
    y_dev: np.ndarray,
    oof_probs_dict: dict[str, np.ndarray],
    n_bins: int = 10,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Menghitung Brier, ECE (10 bin seragam), calibration intercept/slope, dan tabel bin reliability dari OOF Dev."""
    sum_rows: list[dict[str, Any]] = []
    bin_rows: list[dict[str, Any]] = []
    edges = np.linspace(0.0, 1.0, n_bins + 1)

    for model_name, prob in oof_probs_dict.items():
        if np.any(np.isnan(prob)):
            raise ValueError(f"Prediksi OOF {model_name} mengandung NaN.")
        brier = float(brier_score_loss(y_dev, prob))
        # Calibration slope & intercept via logistic recalibration on clipped logit
        p_clip = np.clip(prob, 1e-6, 1.0 - 1e-6)
        logits = np.log(p_clip / (1.0 - p_clip)).reshape(-1, 1)
        lr_cal = LogisticRegression(C=1e6, solver="lbfgs", max_iter=1000)
        lr_cal.fit(logits, y_dev)
        cal_slope = float(lr_cal.coef_[0, 0])
        cal_intercept = float(lr_cal.intercept_[0])

        ece = 0.0
        for b in range(n_bins):
            lo, hi = edges[b], edges[b + 1]
            if b == n_bins - 1:
                mask = (prob >= lo) & (prob <= hi)
            else:
                mask = (prob >= lo) & (prob < hi)
            cnt = int(mask.sum())
            if cnt > 0:
                mean_p = float(prob[mask].mean())
                obs_f = float(y_dev[mask].mean())
                ece += (cnt / len(y_dev)) * abs(obs_f - mean_p)
            else:
                mean_p = float("nan")
                obs_f = float("nan")
            bin_rows.append({
                "model": model_name,
                "bin_index": b + 1,
                "bin_lower": float(lo),
                "bin_upper": float(hi),
                "n_samples": cnt,
                "mean_pred_prob": mean_p,
                "observed_dropout_rate": obs_f,
            })

        sum_rows.append({
            "model": model_name,
            "n_oof": int(len(y_dev)),
            "oof_ap": float(average_precision_score(y_dev, prob)),
            "oof_roc_auc": float(roc_auc_score(y_dev, prob)),
            "oof_brier": brier,
            "oof_ece_10bin": float(ece),
            "calibration_intercept": cal_intercept,
            "calibration_slope": cal_slope,
        })
    return pd.DataFrame(sum_rows), pd.DataFrame(bin_rows)


def extract_logreg_coefficients(fitted_logreg_pipe: Any) -> pd.DataFrame:
    """Mengekstrak koefisien log-odds dan odds ratio dari Pipeline LogisticRegression yang telah di-fit pada Dev."""
    pre = fitted_logreg_pipe.named_steps["preprocessor"]
    clf = fitted_logreg_pipe.named_steps["classifier"]
    names = list(pre.get_feature_names_out())
    coefs = clf.coef_[0]
    rows = []
    for raw_name, beta in zip(names, coefs):
        if raw_name.startswith("num__"):
            scale_group = "numeric_standardized_1SD"
            clean = raw_name.removeprefix("num__")
        elif raw_name.startswith("bin__"):
            scale_group = "binary_0_1"
            clean = raw_name.removeprefix("bin__")
        else:
            scale_group = "nominal_onehot_indicator"
            clean = raw_name.removeprefix("nom__")
        rows.append({
            "feature_transformed": raw_name,
            "feature_clean": clean,
            "scale_group": scale_group,
            "beta_log_odds": float(beta),
            "abs_beta": float(abs(beta)),
            "odds_ratio_exp_beta": float(math.exp(beta)),
            "direction": "Meningkatkan P(Dropout)" if beta > 0 else "Menurunkan P(Dropout)",
        })
    df_coef = pd.DataFrame(rows).sort_values("abs_beta", ascending=False).reset_index(drop=True)
    df_coef["intercept_log_odds"] = float(clf.intercept_[0])
    df_coef["methodological_note"] = (
        "Asosiatif (non-kausal) pada Development Set (n=3.539). Fitur numerik berdistribusi terstandarisasi (per 1 SD), "
        "sedangkan fitur biner/one-hot berskala indikator {0,1}; besar beta antar-kelompok skala tidak dapat dibandingkan mentah."
    )
    return df_coef


def compute_subgroup_wilson_audit(
    df_eval: pd.DataFrame,
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = THRESHOLD_DEFAULT,
) -> pd.DataFrame:
    """Compute subgroup Recall & FPR with 95% Wilson CI and sample-size evidence status."""
    age = df_eval["Age at enrollment"]
    age_grp = pd.Series(
        np.where(age <= 20, "<=20 tahun", np.where(age <= 25, "21-25 tahun", ">25 tahun")),
        index=df_eval.index,
    )
    slices: list[tuple[str, str, np.ndarray]] = [
        ("Gender", "0 (Perempuan)", (df_eval["Gender"] == 0).to_numpy()),
        ("Gender", "1 (Laki-laki)", (df_eval["Gender"] == 1).to_numpy()),
        ("Scholarship holder", "0 (Tidak)", (df_eval["Scholarship holder"] == 0).to_numpy()),
        ("Scholarship holder", "1 (Ya)", (df_eval["Scholarship holder"] == 1).to_numpy()),
        ("Kelompok Usia", "<=20 tahun", (age_grp == "<=20 tahun").to_numpy()),
        ("Kelompok Usia", "21-25 tahun", (age_grp == "21-25 tahun").to_numpy()),
        ("Kelompok Usia", ">25 tahun", (age_grp == ">25 tahun").to_numpy()),
        ("Displaced", "0 (Tidak)", (df_eval["Displaced"] == 0).to_numpy()),
        ("Displaced", "1 (Ya)", (df_eval["Displaced"] == 1).to_numpy()),
        ("Internasional", "0 (Tidak)", (df_eval["International"] == 0).to_numpy()),
        ("Internasional", "1 (Ya)", (df_eval["International"] == 1).to_numpy()),
    ]
    rows = []
    for sname, sval, mask in slices:
        yt = y_true[mask]
        yp = y_prob[mask]
        m = compute_binary_metrics(yt, yp, threshold)
        n_tot = int(len(yt))
        n_pos = int((yt == 1).sum())
        n_neg = int((yt == 0).sum())
        rec_lo, rec_hi = wilson_interval(m["tp"], n_pos)
        fpr_lo, fpr_hi = wilson_interval(m["fp"], n_neg)
        status = "SCREENING_OK" if (n_tot >= 50 and n_pos >= 30 and n_neg >= 30) else "INSUFFICIENT_EVIDENCE"
        rows.append({
            "subgroup_name": sname,
            "subgroup_value": sval,
            "n_total": n_tot,
            "n_positive": n_pos,
            "n_negative": n_neg,
            "prevalence_dropout": float(n_pos / n_tot) if n_tot > 0 else float("nan"),
            "tp": m["tp"],
            "fp": m["fp"],
            "tn": m["tn"],
            "fn": m["fn"],
            "ap": m["ap"],
            "precision": m["precision"],
            "recall": m["recall"],
            "recall_ci_lower": rec_lo,
            "recall_ci_upper": rec_hi,
            "fpr": m["fpr"],
            "fpr_ci_lower": fpr_lo,
            "fpr_ci_upper": fpr_hi,
            "f1": m["f1"],
            "evidence_status": status,
        })
    return pd.DataFrame(rows)
