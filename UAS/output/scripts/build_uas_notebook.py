"""Membangun dan mengeksekusi UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb (18 bagian resmi, zero TODO, path relatif)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

UAS_OUT = Path(__file__).resolve().parents[1]
UAS_DIR = UAS_OUT.parent
NB_PATH = UAS_DIR / "05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb"


def md(text: str):
    return new_markdown_cell(text.strip() + "\n")


def code(src: str):
    return new_code_cell(src.strip() + "\n")


SUMMARY_200_300 = (
    "Putus studi mahasiswa (*dropout*) pada tahun pertama berdampak langsung pada pemborosan biaya "
    "pendidikan mahasiswa dan kapasitas pembelajaran perguruan tinggi, sehingga sistem peringatan dini "
    "(*early warning system*) diperlukan untuk membantu dosen wali memprioritaskan konseling belajar "
    "secara suportif dan sukarela. Namun, banyak studi prediksi dini mencampurkan nilai Semester Kedua "
    "atau variabel pembayaran tanpa cap waktu pembaruan yang jelas sehingga berisiko memicu kebocoran waktu "
    "(*temporal data leakage*). Penelitian ini menetapkan setiap baris mahasiswa sebagai unit analisis pada "
    "titik prediksi akhir Semester Pertama menggunakan 28 fitur sah (13 numerik, 6 biner, dan 9 kategorikal "
    "nominal) dari dataset UCI `#697` (*N* = 4.424), dengan target biner `Dropout` (1; 32,12%) melawan "
    "gabungan `Graduate` dan `Enrolled` (0; 67,88%). Penelitian menggunakan protokol utama *Stratified "
    "5-Fold Cross-Validation* pada *Development Set* (*n* = 3.539) untuk mengevaluasi sepuluh konfigurasi "
    "model (`DummyClassifier`, Regresi Logistik, pohon keputusan, *Random Forest*, *Gradient Boosting*, dan "
    "*MLP*). Tiga konfigurasi pohon yang di-*tune* menggunakan *inner 3-fold* untuk pencarian *hyperparameter*, "
    "`LogisticRegression (C = 0,3)` dievaluasi sebagai konfigurasi tetap ber-provenance P12, sedangkan *MLP* "
    "utama dievaluasi dengan konfigurasi tetap dan *early stopping*. Secara terpisah, penelitian menjalankan "
    "*Harmonized 5×3 Nested Cross-Validation* pada lima keluarga model, termasuk *MLP* tanpa *early stopping*, "
    "sebagai pemeriksaan komparabilitas tambahan, disertai perbandingan deskriptif partisi uji historis (*n* = 885). "
    "Pertanyaan riset menguji daya diskriminasi, kalibrasi, biaya waktu, penyensoran kanan `Enrolled`, serta "
    "ketidakpastian subkelompok terhadap risiko positif palsu dan negatif palsu."
)

CONCLUSION_300_500 = (
    "Evaluasi komparatif yang menekan risiko kebocoran waktu di atas 28 fitur terbatas akhir Semester Pertama dataset "
    "UCI `#697` (*N* = 4.424) menunjukkan bahwa peningkatan kompleksitas model nonlinier tidak "
    "menghasilkan keunggulan yang konsisten atas model linear terregularisasi. Berdasarkan bukti "
    "utama pada *5-Fold Stratified Cross-Validation* di *Development Set* (*n* = 3.539), seluruh model "
    "pembelajar melampaui *baseline* `DummyClassifier` (*Mean CV AP* = 0,3213 ± 0,0007). Penyetelan "
    "*Nested Cross-Validation* memulihkan pohon keputusan tunggal dari *overfitting* berat (0,5164 ± "
    "0,0213 menjadi 0,7492 ± 0,0232), sementara *Random Forest* mencatat 0,8145 ± 0,0107, *MLP* (`ES`) "
    "mencatat 0,7939 ± 0,0127, dan *Gradient Boosting* mencatat *Mean CV AP* numerik tertinggi sebesar "
    "0,8226 ± 0,0229. Meskipun demikian, `LogisticRegression (C = 0,3)` mencapai 0,8219 ± 0,0218 dengan "
    "selisih rata-rata hanya +0,0008 ± 0,0133 relatif kecil terhadap variasi antar-lipatan (`GB` unggul "
    "pada 2 dari 5 lipatan dan `LogReg` pada 3 dari 5 lipatan); tanpa uji inferensial formal karena "
    "lipatan validasi silang tidak saling bebas, keunggulan statistik tidak disimpulkan. Kedua model "
    "memiliki kualitas kalibrasi *out-of-fold* yang berimbang (*GB Brier* 0,1194 dan *ECE-10* 0,0121 vs. "
    "`LogReg` *slope* 0,9817 dan *intercept* -0,0128), namun Regresi Logistik memiliki kesenjangan "
    "*Train–CV* terkecil di antara model pembelajar prediktif (+0,0256), median waktu *single-fit Dev-only* satu estimator terpilih lebih cepat (0,1238 detik vs. 2,7504 detik pada "
    "*GB*, atau 22,2 kali di luar biaya pencarian *Nested-CV*), serta bobot *log-odds*. Keputusan mempertahankan "
    "`LogisticRegression (C = 0,3)` sebagai model acuan ditetapkan murni berdasarkan bukti *Development Set* tersebut dan "
    "tidak memakai skor partisi uji historis sebagai dasar seleksi. Keseragaman protokol *5×3 Nested-CV* (dengan anggaran kandidat yang "
    "berbeda antarkeluarga) memilih `C = 0,3` pada 4 dari 5 lipatan (`0,8216 ± 0,0219`), sedangkan `MLP` "
    "tanpa *early stopping* memicu `ConvergenceWarning` pada `max_iter = 300` dan *overfit* (*Train AP* "
    "0,9955; *CV AP* 0,7898 ± 0,0195). Secara terpisah, perbandingan deskriptif di partisi uji historis (*n* = 885; "
    "ambang evaluasi 0,50 yang belum dikalibrasi untuk kuota konseling) mencatat *AP* 0,8328 "
    "dan *Brier* 0,1161, dengan 65,79%–83,33% positif palsu berasal dari mahasiswa *Enrolled* tersensor "
    "kanan (eksklusi eksploratif *Enrolled* menaikkan prevalensi positif dari 32,12% ke 39,15% dan `Dummy AP` ke 0,3915). Karena riwayat pemakaian partisi uji sejak P11–P12, ketiadaan validasi eksternal, dan "
    "ketidakpastian Wilson 95% subkelompok kecil (`Beasiswa n_pos = 19`), model hanya layak sebagai "
    "prototipe skrining pendukung keputusan (`human-in-the-loop`), dan menuntut analisis kesintasan "
    "serta validasi eksternal di Indonesia."
)


def build_notebook_cells():
    wc_sum = len(SUMMARY_200_300.replace("*", "").replace("`", "").split())
    wc_con = len(CONCLUSION_300_500.replace("*", "").replace("`", "").split())
    assert 200 <= wc_sum <= 300, f"Summary word count out of 200-300: {wc_sum}"
    assert 300 <= wc_con <= 500, f"Conclusion word count out of 300-500: {wc_con}"
    print(f"Verified notebook word counts: Section 2 = {wc_sum} words (200-300), Section 16 = {wc_con} words (300-500)")

    cells = []
    cells.append(md(
        "# UAS Individu Pembelajaran Mesin\n"
        "## Artikel Ilmiah dan Artefak Reproducibility\n\n"
        "Notebook ini merupakan artefak pelaporan dan verifikasi resmi artikel UAS di atas dataset UCI `#697`. Sesuai prinsip transparansi reproduksibilitas, sumber hasil di dalam notebook ini dipisahkan secara eksplisit menjadi empat kategori:\n"
        "1. **Eksekusi langsung (*live*) di dalam notebook:** Audit skema dataset mentah, pemisahan partisi 80/20, `ColumnTransformer` (228 kolom fitur pada *Development Set*), *5-Fold Stratified CV* langsung pada 7 konfigurasi dasar non-grid beserta pelacakan `ConvergenceWarning`, dan rekonsiliasi matriks kebingungan `LogisticRegression (C=0,3)`.\n"
        "2. **Keluaran eksperimen inti dari skrip eksternal (`experiments/final/` & `experiments/harmonized_nested_cv/`):** Penyetelan penuh *Nested-CV* model pohon, *benchmark* waktu 5 ulangan, protokol terpisah *Harmonized 5×3 Nested-CV*, dan audit status penghentian *MLP*.\n"
        "3. **Tabel & gambar publikasi (`tables/` & `figures/`):** Dibangun oleh `output/scripts/build_uas_figures_and_tables.py`.\n"
        "4. **Verifikasi terprogram & preflight lingkungan:** Memeriksa kesesuaian versi runtime terhadap `reproducibility/environment.json` sebelum menerapkan batas paritas numerik ketat `1e-6`.\n\n"
        "```powershell\n"
        "# A. Perintah berikut hanya meregenerasi hasil eksperimen ML inti (belum me-rebuild tabel publikasi, gambar, manuskrip, notebook, & PDF):\n"
        "cd UAS/output/reproducibility\n"
        "python scripts/run_cv.py; python scripts/run_benchmark.py; python scripts/run_harmonized_nested_cv.py; python scripts/audit_mlp_warnings.py\n\n"
        "# B. Pipeline lengkap terpisah untuk me-rebuild tabel, gambar, notebook (fresh kernel), manuskrip MD/DOCX, PDF (Windows Word COM), & validasi:\n"
        "python scripts/run_full_pipeline.py --mode verify-and-rebuild   # memakai artefak CV terverifikasi (REUSE_OF_VERIFIED_ARTIFACTS)\n"
        "python scripts/run_full_pipeline.py --mode full-rerun           # menghitung ulang seluruh CV dari dataset mentah + rebuild semua dokumen\n"
        "```\n\n"
        "**Ketentuan utama yang dipenuhi dan diungkapkan secara jujur:**\n"
        "- Dikerjakan menggunakan data publik legal (`UCI ID #697`, lisensi `CC BY 4.0`) tanpa data pribadi (PII) maupun kredensial.\n"
        "- Seluruh prapemrosesan dibungkus di dalam `Pipeline(ColumnTransformer)` dan menekan risiko *temporal data leakage* fitur Semester Kedua.\n"
        "- Peringatan konvergensi (`ConvergenceWarning`) tidak disembunyikan secara global; audit status penghentian *MLP* ditampilkan eksplisit.\n"
        "- Kandidat `LogisticRegression (C = 0,3)` memiliki provenance pemilihan pada P12 yang melibatkan partisi uji historis (`n = 885`); dalam penelitian UAS ini konfigurasi tersebut dievaluasi kembali pada *Development Set* (`n = 3.539`, termasuk pemeriksaan tambahan *Harmonized 5×3 Nested-CV*), sementara partisi `n = 885` disajikan hanya sebagai perbandingan deskriptif historis."
    ))

    cells.append(md(
        "## 1. Identitas dan pernyataan integritas\n\n"
        "- **Nama:** Fadli Hifziansyah\n"
        "- **NIM:** 241730042\n"
        "- **Kelas:** 5 INF B (Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)\n"
        "- **Judul artikel:** Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama\n"
        "- **Tanggal pengerjaan:** 2026-12-12\n"
        "- **Folder artefak relatif:** `UAS/output/` (naskah final: `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx`, paket reproduksibilitas: `UAS/output/reproducibility/`)\n"
        "- **Calon jurnal dan status SINTA:** KONSTELASI: Konvergensi Teknologi dan Sistem Informasi (Universitas Atma Jaya Yogyakarta, P-ISSN 2776-3102, E-ISSN 2776-3374, terindeks SINTA 4 per profil `sinta.kemdiktisaintek.go.id/journals/profile/11794`)\n"
        "- **Status artikel:** Draf penelitian / belum disubmit (*Not submitted*)\n\n"
        "**Pernyataan:** Saya menyatakan bahwa data, kode, hasil, sitasi, bukti proses editorial, dan kontribusi yang dilaporkan dapat diverifikasi serta tidak direkayasa. `[PERLU VERIFIKASI PENULIS: konfirmasi akhir oleh mahasiswa sebelum pengumpulan]`"
    ))

    cells.append(md(f"## 2. Ringkasan proyek dan pertanyaan riset ({wc_sum} kata)\n\n{SUMMARY_200_300}"))

    cells.append(md(
        "## 3. Konfigurasi reproducibility\n\n"
        "Menetapkan *random seed* (`SEED = 42`), mendeteksi akar folder proyek secara relatif (*tanpa path absolut pribadi*), dan mencatat versi perangkat lunak aktual dari lingkungan eksekusi."
    ))

    cells.append(code("""
from pathlib import Path
import json
import os
import platform
import sys
import warnings

import joblib
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
import sklearn

from sklearn.exceptions import ConvergenceWarning
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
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
from sklearn.model_selection import StratifiedKFold, cross_validate, train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier

# Resolusi path relatif (berfungsi bila dijalankan dari UAS/, UAS/output/, atau root workspace)
cwd = Path.cwd().resolve()
UAS_DIR = next((p for p in [cwd, *cwd.parents] if (p / "output" / "reproducibility" / "src" / "config.py").is_file()), None)
if UAS_DIR is None:
    if (cwd / "UAS" / "output" / "reproducibility" / "src" / "config.py").is_file():
        UAS_DIR = cwd / "UAS"
    else:
        raise FileNotFoundError("Direktori UAS/output/reproducibility tidak ditemukan dari working directory saat ini.")

OUT_DIR = UAS_DIR / "output"
REPRO_ROOT = OUT_DIR / "reproducibility"
EXP_FINAL = OUT_DIR / "experiments" / "final"
EXP_HARM = OUT_DIR / "experiments" / "harmonized_nested_cv"
TABLES_DIR = OUT_DIR / "tables"
FIGURES_DIR = OUT_DIR / "figures"

if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import (
    BINARY_FEATURES,
    BINARY_TARGET_COL,
    CV_N_SPLITS,
    EXCLUDED_PAYMENT_FEATURES,
    EXCLUDED_SEM2_FEATURES,
    EXPECTED_LF_SHA256,
    FEATURES_28,
    NOMINAL_FEATURES,
    NUMERIC_FEATURES,
    RAW_DATA_PATH,
    SEED,
    TARGET_COL,
    THRESHOLD_DEFAULT,
)
from src.data_loader import audit_dataset_summary, compute_lf_sha256, create_locked_split, load_raw_dataset
from src.evaluation import compute_binary_metrics, manual_verify_confusion_metrics
from src.models import get_base_candidates
from src.preprocessing import build_preprocessor, validate_feature_columns

np.random.seed(SEED)  # Catatan: warning tidak disembunyikan agar ConvergenceWarning tetap tercatat transparan

VERSIONS = {
    "python": sys.version.split()[0],
    "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
    "logical_cores": int(os.cpu_count() or 1),
    "numpy": np.__version__,
    "pandas": pd.__version__,
    "scikit_learn": sklearn.__version__,
    "scipy": scipy.__version__,
    "matplotlib": matplotlib.__version__,
    "joblib": joblib.__version__,
    "seed": SEED,
    "uas_dir_relative": UAS_DIR.name,
}
(EXP_FINAL / "notebook_runtime_env.json").write_text(json.dumps(VERSIONS, indent=2), encoding="utf-8")
print(json.dumps(VERSIONS, indent=2))
"""))

    cells.append(md(
        "## 4. Sumber data dan lisensi\n\n"
        "- **Nama & URL Resmi Dataset:** *Predict Students' Dropout and Academic Success*, UCI Machine Learning Repository (Dataset ID `#697`), URL: `https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success`\n"
        "- **DOI Dataset & Artikel Sumber:** DOI Dataset `10.24432/C5MC89`; artikel deskripsi oleh V. Realinho, J. Machado, L. Baptista, dan M. V. Martins, *Data* 7(11), art. 146 (2022), DOI `10.3390/data7110146`.\n"
        "- **Pemilik & Lisensi:** Polytechnic Institute of Portalegre, Portugal; lisensi **Creative Commons Attribution 4.0 International (CC BY 4.0)**.\n"
        "- **Periode, Populasi, & Unit Analisis:** Catatan administratif mahasiswa program sarjana lintas bidang studi. Sumber publik tidak mencantumkan kolom tahun pendaftaran eksplisit ataupun nomor induk mahasiswa berulang (terdapat 10 kombinasi unik nilai indikator ekonomi makro), sehingga setiap baris diperlakukan sebagai satu unit analisis mahasiswa.\n"
        "- **Cara Memperoleh Data:** Tersedia skrip pengunduh resmi terverifikasi checksum SHA-256 (`UAS/output/reproducibility/scripts/download_data.py`), serta salinan mentah read-only berlisensi CC BY 4.0 di `UAS/output/reproducibility/data/raw/dataset-asli.csv`.\n"
        "- **Tanggal Pengunduhan:** Waktu pengunduhan historis awal tidak tercatat otomatis pada log P11; berkas lokal bertimestamp `2026-11-26` dengan SHA-256 LF resmi yang diverifikasi ulang programatis pada sel berikut.\n"
        "- **Batasan & Potensi Bias:** Kekhususan kurikulum dan skema beasiswa Portugal, absennya variabel psikologis/non-akademik pasca-Semester 1, serta fenomena *right-censoring* pada `17,95%` mahasiswa berstatus `Enrolled`."
    ))

    cells.append(code("""
DATA_PATH = RAW_DATA_PATH
TARGET = BINARY_TARGET_COL
TASK_TYPE = "classification"

assert DATA_PATH.is_file(), f"Dataset tidak ditemukan di {DATA_PATH}"
lf_hash = compute_lf_sha256(DATA_PATH)
assert lf_hash == EXPECTED_LF_SHA256
df = load_raw_dataset(DATA_PATH, verify_hash=True)

print("Path relatif :", DATA_PATH.relative_to(UAS_DIR))
print("SHA-256 LF   :", lf_hash)
print("Dimensi (+1 target biner):", df.shape)
display(df.head(3))
"""))

    cells.append(md(
        "## 5. Audit dataset\n\n"
        "**Ringkasan Temuan & Tindakan:**\n"
        "- Ukuran mentah tepat **4.424 baris × 37 kolom asli** (0 nilai hilang, 0 baris duplikat identik).\n"
        "- Satu karakter *trailing tab* (`\\t`) bawaan UCI pada nama kolom `Daytime/evening attendance` dinormalisasi di memori saat pemuatan tanpa mengubah berkas mentah.\n"
        "- Distribusi target asli: `Graduate = 2.209 (49,93%)`, `Dropout = 1.421 (32,12%)`, dan `Enrolled = 794 (17,95%)`. Pemetaan biner `label_dropout = (Target == 'Dropout')` menghasilkan ketidakseimbangan moderat (`32,12%` positif lawan `67,88%` negatif), sehingga *Average Precision* (*AP*) dipilih sebagai metrik utama.\n"
        "- **Risiko *right-censoring*:** Kelas negatif (`0`) mencampurkan mahasiswa lulus (`Graduate`) dan mahasiswa aktif (`Enrolled`) yang hasil akhirnya belum teramati; oleh sebab itu kelas negatif bukan jaminan kelulusan akhir dan diuji lanjut melalui analisis sensitivitas tanpa `Enrolled`.\n"
        "- Kelompok penting untuk audit keadilan: `Gender`, `Scholarship holder`, `Age at enrollment`, `Displaced`, dan `International`."
    ))

    cells.append(code("""
audit_info = audit_dataset_summary(df)
print("Ringkasan Audit Programatis:")
print(json.dumps(audit_info, indent=2))

raw_cols = [c for c in df.columns if c != BINARY_TARGET_COL]
ringkasan = pd.DataFrame({
    "dtype": df[raw_cols].dtypes.astype(str),
    "missing": df[raw_cols].isna().sum(),
    "unique": df[raw_cols].nunique(dropna=False),
})
display(ringkasan.head(12))

fig_eda = plt.imread(FIGURES_DIR / "fig01_distribusi_target_dan_fitur_s1.png")
plt.figure(figsize=(10, 4.4))
plt.imshow(fig_eda)
plt.axis("off")
plt.title("Gambar 1. Profil Target Asli dan Capaian Lulus Semester Pertama (UCI #697)")
plt.show()
"""))

    cells.append(md(
        "## 6. Pemisahan data dan pencegahan leakage\n\n"
        "- **Pembatasan Fitur Akhir Semester Pertama:** Dari 36 kandidat kolom (di luar `Target`), `6` kolom capaian Semester Kedua (`Curricular units 2nd sem ...`) dikeluarkan karena merepresentasikan informasi masa depan (*temporal data leakage*). Selain itu, `2` kolom pembayaran (`Debtor`, `Tuition fees up to date`) dikeluarkan secara konservatif karena dokumentasi UCI `#697` tidak mencantumkan cap waktu apakah status pembayaran tercatat pada Semester Pertama atau diperbarui hingga tahun berikutnya. Tersisa tepat **28 fitur sah** (`13` numerik, `6` biner, `9` kategorikal nominal).\n"
        "- **Pembagian Partisi & Pengungkapan Historis:** Dataset dibagi secara berstrata terhadap `Target` 3-kelas (`SEED = 42`) menjadi **Development Set 80% (`n = 3.539`; 1.137 `Dropout`)** dan **Partisi Uji 20% (`n = 885`; 284 `Dropout`)**. Indeks partisi `n = 885` yang identik pernah dievaluasi pada Pertemuan 11 dan 12 (termasuk pemilihan awal kandidat `LogisticRegression C = 0,3` pada P12), sehingga partisi `n = 885` **tidak diklaim sebagai *blind test* independen baru** dan kandidat `C = 0,3` **tidak diklaim sejak awal dipilih murni tanpa keterlibatan partisi uji**. Pada tahap UAS, evaluasi komparatif lintas keluarga, penyetelan *Nested-CV* model pohon, kalibrasi OOF, *benchmark* waktu, serta pemeriksaan internal *5×3 Nested-CV* (`C = 0,3` terpilih pada 4/5 lipatan luar) dijalankan di *Development Set*, sedangkan partisi `n = 885` disajikan hanya sebagai perbandingan deskriptif historis."
    ))

    cells.append(code("""
print(f"Fitur numerik ({len(NUMERIC_FEATURES)}):", NUMERIC_FEATURES)
print(f"Fitur biner   ({len(BINARY_FEATURES)}):", BINARY_FEATURES)
print(f"Fitur nominal ({len(NOMINAL_FEATURES)}):", NOMINAL_FEATURES)
print("Dikeluarkan Sem-2  :", EXCLUDED_SEM2_FEATURES)
print("Dikeluarkan Bayar  :", EXCLUDED_PAYMENT_FEATURES)

locked = create_locked_split(df, seed=SEED)
X_train, X_test = locked["X_dev"], locked["X_test"]
y_train, y_test = locked["y_dev"], locked["y_test"]
df_dev_full, df_test_full = locked["df_dev"], locked["df_test"]

validate_feature_columns(X_train)
print(f"\\nDevelopment Set : {X_train.shape}, positif={int(y_train.sum())} ({y_train.mean()*100:.2f}%)")
print(f"Test Historis   : {X_test.shape}, positif={int(y_test.sum())} ({y_test.mean()*100:.2f}%)")
assert set(locked["idx_dev"]).isdisjoint(set(locked["idx_test"]))
"""))

    cells.append(md(
        "## 7. Pipeline preprocessing\n\n"
        "Seluruh transformasi yang mempelajari statistik data dibungkus ke dalam `ColumnTransformer` di dalam `Pipeline` sehingga di-*fit* ulang secara terisolasi pada setiap lipatan latih:\n"
        "- `13` fitur numerik: `SimpleImputer(strategy='median')` + `StandardScaler()`.\n"
        "- `6` fitur biner `{0, 1}`: `SimpleImputer(strategy='most_frequent')` (skala asli dipertahankan).\n"
        "- `9` fitur kategorikal nominal: `SimpleImputer(strategy='most_frequent')` + `OneHotEncoder(handle_unknown='ignore', sparse_output=False)` agar kode kategori integer tidak ditafsirkan sebagai urutan numerik."
    ))

    cells.append(code("""
preprocessor_preview = build_preprocessor()
X_dev_transformed = preprocessor_preview.fit_transform(X_train)
print("Bentuk matriks pasca-ColumnTransformer pada Development Set:", X_dev_transformed.shape)
display(preprocessor_preview)
"""))

    cells.append(md(
        "## 8. Baseline dan model kandidat\n\n"
        "Membandingkan satu *baseline* tanpa fitur (`DummyClassifier(strategy='prior')`) dengan empat keluarga algoritma berbeda: model linear (`LogisticRegression` `C=1,0` & `C=0,3`), pohon keputusan tunggal (`DecisionTree` bawaan & *Nested-CV*), ansambel pohon (`RandomForest` *bagging* & `GradientBoosting` *boosting*, masing-masing bawaan & *Nested-CV*), serta jaringan saraf (`MLPClassifier` satu lapisan tersembunyi 32 neuron *ReLU*, `early_stopping=True`), ditambah protokol penyetaraan *Harmonized 5×3 Nested-CV*."
    ))

    cells.append(code("""
MODELS_FAST = get_base_candidates(seed=SEED)
CV = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)
PRIMARY_METRIC = "average_precision"
print("Daftar model dasar untuk verifikasi runtime langsung:", list(MODELS_FAST.keys()))
print("Skema CV utama:", CV)
"""))

    cells.append(md(
        "## 9. Validasi dan perbandingan model (eksekusi langsung & rekonsiliasi skrip)\n\n"
        "Sel di bawah **menjalankan langsung secara *live*** *5-Fold Stratified CV* pada *Development Set* untuk 7 model non-grid (sambil merekam `ConvergenceWarning` tanpa penindasan), lalu mencocokkannya dengan hasil lengkap 10 konfigurasi dari `reproducibility/scripts/run_cv.py` (`experiments/final/cv_10_models_summary.csv`) serta *benchmark* waktu murni di *Development Set* (`run_benchmark.py`, `n_fit=2.831, n_pred=708`, nol akses `X_test`)."
    ))

    cells.append(code("""
# Verifikasi live CV pada 7 model non-grid beserta pelacakan ConvergenceWarning
live_rows = []
for m_name, pipe in MODELS_FAST.items():
    with warnings.catch_warnings(record=True) as cw:
        warnings.simplefilter("always", ConvergenceWarning)
        res = cross_validate(
            clone(pipe), X_train, y_train, cv=CV,
            scoring={"ap": "average_precision", "roc": "roc_auc"},
            return_train_score=True, n_jobs=1
        )
    conv_n = sum(1 for w in cw if issubclass(w.category, ConvergenceWarning))
    live_rows.append({
        "model": m_name,
        "live_train_ap": float(res["train_ap"].mean()),
        "live_cv_ap": float(res["test_ap"].mean()),
        "live_sd_ap": float(res["test_ap"].std(ddof=1)),
        "live_roc_auc": float(res["test_roc"].mean()),
        "live_conv_warnings": conv_n,
    })
live_df = pd.DataFrame(live_rows)
display(live_df.round(4))

cv_sum_full = pd.read_csv(EXP_FINAL / "cv_10_models_summary.csv")
cv_folds_full = pd.read_csv(EXP_FINAL / "cv_10_models_per_fold.csv")
merged_chk = live_df.merge(cv_sum_full[["model", "mean_cv_ap"]], on="model")
max_diff_live = float(np.max(np.abs(merged_chk["live_cv_ap"] - merged_chk["mean_cv_ap"])))

import platform as _pf, sklearn as _skl
locked_env_meta = json.loads((REPRO_ROOT / "environment.json").read_text(encoding="utf-8"))
locked_pkgs_meta = locked_env_meta.get("packages", {})
env_exact_match = (
    _pf.python_version() == locked_env_meta.get("python")
    and _skl.__version__ == locked_pkgs_meta.get("scikit_learn")
    and np.__version__ == locked_pkgs_meta.get("numpy")
)
print(f"Verifikasi kesesuaian live CV vs CSV artefak (max diff AP): {max_diff_live:.3e} | exact_locked_env={env_exact_match}")
if env_exact_match:
    assert max_diff_live <= 1e-6, f"Strict parity gagal pada locked environment: {max_diff_live:.3e} > 1e-6"
    print("STRICT_NUMERICAL_PARITY_STATUS: PASS (<= 1.0e-06 pada locked environment)")
else:
    assert np.all((merged_chk["live_cv_ap"] >= 0.0) & (merged_chk["live_cv_ap"] <= 1.0) & ~merged_chk["live_cv_ap"].isna())
    print(
        f"STRICT_NUMERICAL_PARITY_STATUS: NOT_VERIFIABLE_ENVIRONMENT_MISMATCH "
        f"(runtime Python {_pf.python_version()} / sklearn {_skl.__version__} != "
        f"locked Python {locked_env_meta.get('python')} / sklearn {locked_pkgs_meta.get('scikit_learn')}; "
        f"toleransi 1.0e-06 TIDAK dilonggarkan)"
    )

display(cv_sum_full[[
    "model", "mean_train_ap", "mean_cv_ap", "sd_cv_ap", "gap_train_cv_ap",
    "mean_cv_roc_auc", "mean_cv_f1", "mean_cv_brier"
]].round(4))

print("\\nSkor Validation AP per Lipatan (Fold 1..5):")
display(cv_folds_full.pivot(index="model", columns="fold", values="val_ap").round(4))

print("\\nBenchmark Waktu Komputasi Dev-Only (n_fit=2.831, n_pred=708, 5 ulangan, n_jobs=1):")
timing_dev = pd.read_csv(EXP_FINAL / "timing_benchmark_dev_only.csv")
display(timing_dev[["model", "n_fit_dev", "n_pred_dev", "fit_median_sec", "predict_median_sec"]].round(4))

fig2 = plt.imread(FIGURES_DIR / "fig02_perbandingan_cv_10_model.png")
plt.figure(figsize=(10, 5.4))
plt.imshow(fig2)
plt.axis("off")
plt.title("Gambar 2. Perbandingan 5-Fold CV 10 Model dan Biaya Waktu Fit Dev-Only")
plt.show()
"""))

    cells.append(md(
        "## 10. Tuning hyperparameter, kalibrasi OOF, audit konvergensi MLP, dan interpretabilitas\n\n"
        "- **Pembedaan Status Tuning:** Pada protokol utama 10-model, `DummyClassifier`, `LogisticRegression (C=1,0)`, `DecisionTree (default)`, `RandomForest (default)`, dan `GradientBoosting (default)` tanpa penyetelan; `LogisticRegression (C=0,3)` berasal dari riwayat eksplorasi P12 (melibatkan partisi uji historis, sehingga tidak diklaim independen sejak awal) dan `MLPClassifier (ES)` memakai parameter tetap P13; sedangkan tiga model pohon (`Nested-CV`) menjalani `GridSearchCV` 3-lipatan dalam.\n"
        "- **Keseragaman Protokol *5×3 Nested-CV* (`run_harmonized_nested_cv.py`):** Menyamakan `outer 5-fold`, `inner 3-fold`, *Pipeline*, dan metrik *AP*, tetapi **tidak** menyamakan jumlah kandidat (`6` vs `24` vs `18` vs `24` vs `8` kandidat). `LogisticRegression` memilih `C=0,3` pada 4/5 lipatan di *Development Set* (`0,8216 ± 0,0219`), sedangkan `MLP (no-ES)` berstatus `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING` dengan 125 peringatan (`120` kandidat dalam + `5` refit luar) di `max_iter=300` dan *overfit* (`Train AP = 0,9955`; `CV AP = 0,7898 ± 0,0195`), berbeda dari `MLP (ES)` berstatus `EARLY_STOPPING_TRIGGERED` pada `24–35` iterasi tanpa peringatan.\n"
        "- **Kalibrasi Berimbang & Pemilihan Model (`decision_log/FINAL_MODEL_SELECTION.md`):** `GradientBoosting` sedikit lebih rendah pada *Brier Score* (`0,1194` vs `0,1198`) dan *ECE-10* (`0,0121` vs `0,0165`), sedangkan `LogisticRegression (C=0,3)` lebih dekat ke nilai ideal pada *slope* (`0,9817` vs `1,0682`) dan *intercept* (`-0,0128` vs `+0,0527`). `LogisticRegression (C=0,3)` dipertahankan sebagai acuan karena kompromi *AP* (`+0,0008` tanpa uji inferensial formal), kesenjangan *Train–CV* terkecil di antara model pembelajar prediktif (`+0,0256`), median waktu *single-fit Dev-only* satu estimator terpilih `22,2×` lebih cepat (di luar biaya pencarian *Nested-CV*), dan keterjelasan *log-odds*."
    ))

    cells.append(code("""
harm_sum = pd.read_csv(EXP_HARM / "harmonized_cv_summary.csv")
harm_folds = pd.read_csv(EXP_HARM / "harmonized_cv_per_fold.csv")
print("Ringkasan Keseragaman Protokol 5x3 Nested-CV (Development Set, anggaran kandidat tidak sama):")
display(harm_sum[["model", "mean_train_ap", "mean_cv_ap", "sd_cv_ap", "mean_cv_roc_auc", "mean_cv_brier"]].round(4))

print("\\nAudit Status Penghentian & Warning MLP (reproducibility/scripts/audit_mlp_warnings.py):")
mlp_audit = pd.read_csv(EXP_HARM / "mlp_convergence_audit.csv")
display(mlp_audit[mlp_audit["eval_level"] == "outer_fold"][["model", "fold", "termination_status", "early_stopping_triggered", "max_iter_reached", "inner_warning_count", "outer_refit_warning_count", "total_warning_count", "n_iter", "max_iter", "train_ap", "val_ap", "val_brier"]].round(4))

print("\\nParameter Terpilih per Outer Fold pada Harmonized Nested-CV:")
display(harm_folds[harm_folds["model"] != "DummyClassifier (prior)"][["model", "fold", "konfigurasi", "inner_best_score_ap", "val_ap"]].round(4))

print("\\nKalibrasi Out-of-Fold (OOF) Development Set (n=3.539):")
oof_cal = pd.read_csv(EXP_FINAL / "oof_calibration_summary.csv")
display(oof_cal.round(4))

print("\\nTop 10 Koefisien Numerik/Biner LogisticRegression (C=0,3, Fit Dev n=3.539) [Non-Kausal]:")
coef_dev = pd.read_csv(EXP_FINAL / "logreg_coefficients_dev.csv")
display(coef_dev[coef_dev["scale_group"] != "nominal_onehot_indicator"][["feature_clean", "scale_group", "beta_log_odds", "odds_ratio_exp_beta", "direction"]].head(10).round(4))

fig5 = plt.imread(FIGURES_DIR / "fig05_kalibrasi_oof_dan_koefisien_logreg.png")
plt.figure(figsize=(10, 4.8))
plt.imshow(fig5)
plt.axis("off")
plt.title("Gambar 5. Diagram Reliabilitas OOF Development Set dan Top-10 Prediktor LogReg (C=0,3)")
plt.show()
"""))

    cells.append(md(
        "## 11. Perbandingan deskriptif pada partisi uji historis (*n* = 885)\n\n"
        "> **Catatan Kejujuran Metodologis:** Partisi `n = 885` ini pernah dievaluasi pada Pertemuan 11 dan 12. Hasil di bawah disajikan semata-mata sebagai **perbandingan deskriptif pada partisi uji historis**, bukan *blind test* independen baru ataupun *external validation*."
    ))

    cells.append(code("""
final_lr = clone(MODELS_FAST["LogisticRegression (C=0.3, P12)"]).fit(X_train, y_train)
y_prob_hist = final_lr.predict_proba(X_test)[:, 1]
m_hist = compute_binary_metrics(y_test, y_prob_hist, THRESHOLD_DEFAULT)
manual_chk = manual_verify_confusion_metrics(m_hist["tp"], m_hist["fp"], m_hist["tn"], m_hist["fn"])
for k, v in manual_chk.items():
    assert abs(m_hist[k] - v) < 1e-12

print("Verifikasi live LogisticRegression (C=0,3) pada partisi uji historis (n=885):")
print(json.dumps(m_hist, indent=2))

test_hist_df = pd.read_csv(TABLES_DIR / "tabel04_evaluasi_test_set_lintas_keluarga.csv")
display(test_hist_df[["model", "ap", "roc_auc", "precision", "recall", "specificity", "f1", "brier", "tp", "fp", "fp_from_enrolled", "fn"]].round(4))

fig3 = plt.imread(FIGURES_DIR / "fig03_evaluasi_test_lintas_keluarga.png")
plt.figure(figsize=(10, 3.8))
plt.imshow(fig3)
plt.axis("off")
plt.title("Gambar 3. Evaluasi Deskriptif Lintas Keluarga Model pada Partisi Uji Historis (n=885)")
plt.show()
"""))

    cells.append(md(
        "## 12. Analisis kesalahan, audit subkelompok, dan sensitivitas\n\n"
        "Menampilkan 4 studi kasus anonim lintas lima keluarga model secara faktual berdasarkan fitur akhir Semester Pertama (pada `#801`, mahasiswa tercatat *Dropout* di akhir periode pengamatan meski melulusi `8/8` mata kuliah Semester Pertama, dan baik waktu terjadinya *dropout* maupun penyebabnya tidak teramati dalam data; pada `#117` tidak diklaim pemulihan pasca-Sem. 1 karena tidak teramati; sedangkan `#535` dimaknai sebagai *False Positive* definisi target operasional di bawah *right-censoring*), audit 11 subkelompok demografis + 2 kelas negatif dengan 95% Wilson CI, serta analisis sensitivitas eksploratif tanpa kelas `Enrolled`. Perubahan *Average Precision* pada analisis tanpa `Enrolled` harus ditafsirkan bersama kenaikan prevalensi kelas positif (`32,12%` menjadi `39,15%`, menggeser `DummyClassifier AP` dari `0,3213` ke `0,3915` atau `+0,0702` poin) dan perubahan komposisi populasi evaluasi, sehingga kenaikan *AP* `0,09–0,13` poin tidak dapat diatribusikan seluruhnya pada peningkatan kemampuan diskriminasi model."
    ))

    cells.append(code("""
print("Studi Kasus Kesalahan Lintas Keluarga Model (4 Kasus Anonim):")
cases_df = pd.read_csv(TABLES_DIR / "tabel05_studi_kasus_kesalahan_lintas_keluarga.csv")
display(cases_df.round(4))

print("\\nAudit Subkelompok dengan 95% Wilson CI (Tabel 6):")
sub_df = pd.read_csv(TABLES_DIR / "tabel06_audit_subkelompok_wilson_95ci.csv")
display(sub_df[["subgroup_name", "subgroup_value", "n_total", "n_positive", "n_negative", "recall", "recall_ci_lower", "recall_ci_upper", "fpr", "fpr_ci_lower", "fpr_ci_upper", "f1", "evidence_status"]].round(4))

fig4 = plt.imread(FIGURES_DIR / "fig04_audit_subkelompok_wilson_ci.png")
plt.figure(figsize=(10, 5.2))
plt.imshow(fig4)
plt.axis("off")
plt.title("Gambar 4. Audit Subkelompok Demografis beserta 95% Wilson Confidence Interval")
plt.show()

print("\\nAnalisis Sensitivitas Eksploratif Tanpa Enrolled (Dropout vs Graduate, Nested-CV):")
sens_df = pd.read_csv(TABLES_DIR / "tabel07_sensitivitas_eksploratif_tanpa_enrolled.csv")
display(sens_df[["model", "n_dev", "mean_train_ap", "mean_cv_ap", "sd_cv_ap", "mean_cv_roc_auc", "mean_cv_f1", "mean_cv_brier", "test_ap_eksploratif"]].round(4))
"""))

    cells.append(md(
        "## 13. Model card dan etika\n\n"
        "Ringkasan terpadu (dokumen penuh tersedia pada `UAS/output/model_card.md`):\n"
        "- **Tujuan Model:** Prototipe penelitian untuk skrining awal risiko *dropout* akhir Semester Pertama menggunakan `LogisticRegression (C=0,3)` dalam `Pipeline(ColumnTransformer)`.\n"
        "- **Pengguna & Konteks Penggunaan:** Peneliti *EDM*, unit analisis akademik, dan dosen pembimbing akademik dalam kerangka `human-in-the-loop` untuk pendampingan belajar suportif serta sukarela.\n"
        "- **Sumber, Lisensi, & Keterbatasan Data:** UCI `#697` (`CC BY 4.0`, DOI `10.24432/C5MC89`), Portugal (*N* = 4.424). Terbatas oleh *right-censoring* kelas `Enrolled` (17,95%), eksklusi variabel pembayaran tanpa cap waktu, pemakaian ulang partisi uji historis (`n = 885`), serta ketiadaan validasi eksternal di Indonesia.\n"
        "- **Kelompok Berisiko & Ketidakpastian:** Penerima beasiswa (*n_pos* = 19, `Recall` 0,3158 `[0,1536–0,5399]`) dan mahasiswa internasional (*n* = 24, *n_pos* = 9) berstatus `INSUFFICIENT_EVIDENCE`; kelompok usia `<= 20` tahun mencatat `Recall` lebih rendah (`0,5047`) dibanding usia `> 25` tahun (`0,7395`, `FPR` `0,1667`) pada ambang `0,50`.\n"
        "- **Larangan Penggunaan:** Dilarang untuk sanksi akademik, pencabutan beasiswa, penentuan kelulusan, penolakan pendaftaran, pelabelan permanen, atau keputusan individual otomatis tanpa manusia.\n"
        "- **Privasi & Pemantauan:** Dataset bebas PII; model **belum di-deploy di produksi kampus**. Rencana pemantauan ke depan mencakup pemeriksaan *data/label drift*, kalibrasi berkala, audit subkelompok antar-angkatan, serta *rollback* bila kinerja atau keadilan menurun."
    ))

    cells.append(md(
        "## 14. Pemetaan bukti ke artikel\n\n"
        "Memuat langsung matriks keterlacakan klaim terhadap artefak bukti (`UAS/output/04_CLAIM_EVIDENCE_MATRIX.csv`)."
    ))

    cells.append(code("""
claim_df = pd.read_csv(OUT_DIR / "04_CLAIM_EVIDENCE_MATRIX.csv")
print(f"Total gugus klaim terpetakan: {len(claim_df)}")
display(claim_df[["Claim ID", "Article Section", "Claim Text", "Evidence File", "Partition", "Verification Status"]])
"""))

    cells.append(md(
        "## 15. Informasi artikel dan bukti proses editorial\n\n"
        "- **Judul artikel:** Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama\n"
        "- **Penulis dan kontribusi:** Fadli Hifziansyah (penulis tunggal; lihat `UAS/output/CONTRIBUTION_STATEMENT.md`, bagian `[PERLU VERIFIKASI PENULIS]`)\n"
        "- **Afiliasi:** Program Studi Informatika, Universitas Islam Negeri Sultan Maulana Hasanuddin Banten, Serang, Indonesia\n"
        "- **Email korespondensi:** `241730042.fadlihifziansyah@uinbanten.ac.id`\n"
        "- **Nama jurnal sasaran:** KONSTELASI: Konvergensi Teknologi dan Sistem Informasi\n"
        "- **URL profil SINTA:** `https://sinta.kemdiktisaintek.go.id/journals/profile/11794` (SINTA 4, P-ISSN 2776-3102, E-ISSN 2776-3374)\n"
        "- **Template yang digunakan:** Salinan resmi `UAS/Template.docx`\n"
        "- **Tanggal submission:** *Not submitted* (belum dikirim)\n"
        "- **Nomor manuskrip:** *Not applicable* (belum ada nomor manuskrip)\n"
        "- **Status editorial:** *Not submitted* (draf siap kirim)\n"
        "- **Berkas naskah final:** `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` dan `.pdf` (15 halaman)"
    ))

    cells.append(md(f"## 16. Kesimpulan yang dapat dipertanggungjawabkan ({wc_con} kata)\n\n{CONCLUSION_300_500}"))

    cells.append(md(
        "## 17. Kontribusi individual dan penggunaan AI\n\n"
        "Rincian lengkap tersedia pada `UAS/output/CONTRIBUTION_STATEMENT.md` dan `UAS/output/AI_USAGE_DISCLOSURE.md`.\n"
        "- **Kontribusi penulis (`[PERLU VERIFIKASI PENULIS]`):** Penetapan fokus studi prediksi Semester Pertama, pemilihan jurnal sasaran KONSTELASI, peninjauan kode/notebook, dan tanggung jawab akademik penuh atas seluruh isi penelitian.\n"
        "- **Bantuan Antigravity:** Rekayasa paket kode portabel `reproducibility/`, pengujian unit (`pytest`), skrip visualisasi berwarna (`fig01`–`fig05`), penataan dokumen `.docx`/`.pdf`, serta penyusunan matriks klaim dan laporan audit.\n"
        "- **Bantuan ChatGPT:** Penyusunan instruksi audit perbaikan dan peninjauan kritis metodologi (*Test Set history*, kesetaraan tuning, *right-censoring* `Enrolled`, batas klaim statistik).\n"
        "- **Cara verifikasi:** Seluruh metrik dijalankan ulang pada dataset resmi UCI `#697`, diuji otomatis melalui `pytest` dan `verify_reproduction.py`, serta dicocokkan langsung dengan tabel CSV dan PDF hasil ekspor Word."
    ))

    cells.append(md(
        "## 18. Checklist pengumpulan final (pelaporan jujur sesuai `UAS_COMPLIANCE_AUDIT.md`)\n\n"
        "- [ ] **`UAS-01` (`PARTIAL` — menunggu konfirmasi penulis):** Identitas mahasiswa lengkap (`NIM 241730042`), namun pernyataan integritas pribadi & kepengarangan pada `REMAINING_AUTHOR_ACTIONS.md` wajib dikonfirmasi langsung oleh mahasiswa.\n"
        "- [x] **`UAS-02` (`PASS`):** Dataset publik legal UCI `#697` (`CC BY 4.0`, DOI `10.24432/C5MC89`), bebas PII, token, kata sandi, dan kredensial.\n"
        "- [x] **`UAS-03` (`PASS`):** Notebook berjalan berurutan dari kernel bersih tanpa penindasan warning global, 0 error, dan 0 penanda tugas tertunda.\n"
        "- [x] **`UAS-04` (`PASS`):** Split 80/20, pembatasan 28 fitur akhir Semester Pertama, dan enkapsulasi `Pipeline(ColumnTransformer)` menekan risiko kebocoran Semester Kedua.\n"
        "- [ ] **`UAS-05` (`PARTIAL` — penyimpangan historis):** Partisi *Test Set* (`n = 885`) pernah dievaluasi pada P11–P12 (termasuk riwayat pemilihan awal `C = 0,3`) sehingga bukan *blind test* murni; pada tahap UAS, evaluasi komparatif, *Nested-CV* (`C = 0,3` terpilih di 4/5 lipatan), kalibrasi OOF, dan *benchmark* waktu dijalankan di *Development Set*, sedangkan hasil `n = 885` disajikan deskriptif.\n"
        "- [ ] **`UAS-06` (`PARTIAL` — keterbatasan perbandingan & MLP):** Protokol *5×3 Nested-CV* menyamakan skema validasi dan metrik, tetapi anggaran kandidat berbeda (`6..24`) dan `MLP no-ES` mencapai `max_iter = 300` dengan `125` `ConvergenceWarning` (`120` inner + `5` outer); reproduksibilitas lolos `pytest` & `verify_reproduction.py`.\n"
        "- [x] **`UAS-07` (`PASS`):** Analisis kesalahan faktual, audit subkelompok Wilson 95% CI, sensitivitas eksploratif tanpa `Enrolled` (beserta penjelasan efek prevalensi `32,12% -> 39,15%` terhadap *AP*), dan *Model Card* lengkap.\n"
        "- [ ] **`UAS-08` (`PARTIAL` — batas cakupan validator otomatis):** Naskah 15 halaman sesuai `Template.docx`, 30 referensi terverifikasi (termasuk literatur 2023–2026), dan `04_CLAIM_EVIDENCE_MATRIX.csv` lulus validasi terprogram atas path, lokasi seksi/tabel, serta seluruh angka klaim; ditandai `PARTIAL` karena validator otomatis bukan pembuktian semantik bahasa alami menyeluruh dan tetap memerlukan telaah naratif manusia (`ACT-04`).\n"
        "- [ ] **`UAS-09` (`PARTIAL` — menunggu konfirmasi kontribusi):** Pengungkapan AI (`Antigravity` & `ChatGPT`) lengkap, tetapi konfirmasi final kontribusi tunggal harus ditandatangani/disetujui penulis pada `REMAINING_AUTHOR_ACTIONS.md`.\n\n"
        "**Berkas notebook resmi:** `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`"
    ))

    nb = new_notebook(cells=cells)
    nb["metadata"]["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    nb["metadata"]["language_info"] = {"name": "python", "version": sys.version.split()[0]}
    nbformat.write(nb, NB_PATH)
    print(f"Wrote notebook skeleton with {len(nb.cells)} cells to {NB_PATH}")


def execute_notebook() -> None:
    nb = nbformat.read(NB_PATH, as_version=4)
    client = NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(UAS_DIR)}})
    client.execute()
    nbformat.write(nb, NB_PATH)

    code_cells = [c for c in nb.cells if c.cell_type == "code"]
    empty_exec = [i for i, c in enumerate(code_cells) if c.execution_count is None]
    errors = []
    for i, c in enumerate(code_cells):
        for out in c.get("outputs", []):
            if out.get("output_type") == "error":
                errors.append((i, out.get("ename"), out.get("evalue")))

    full_txt = json.dumps(nb, ensure_ascii=False)
    assert "TODO" not in full_txt, "Found leftover TODO in notebook!"
    assert not empty_exec, f"Unexecuted code cells: {empty_exec}"
    assert not errors, f"Notebook execution errors: {errors}"
    print(f"Notebook executed cleanly! Total cells={len(nb.cells)}, code cells={len(code_cells)}, errors=0, TODOs=0.")


if __name__ == "__main__":
    build_notebook_cells()
    if "--build-only" not in sys.argv:
        execute_notebook()
