"""Membangun Artikel_Ilmiah_UAS_Final.md dan Artikel_Ilmiah_UAS_Final.docx dari satu sumber teks terverifikasi di atas salinan resmi UAS/Template.docx (Jurnal KONSTELASI SINTA 4)."""
from __future__ import annotations

import csv
import re
import shutil
import zipfile
from pathlib import Path
from typing import Iterable

import docx
import pandas as pd
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Mm, Pt, RGBColor

OUT_DIR = Path(__file__).resolve().parents[1]
TEMPLATE_PATH = OUT_DIR.parent / "Template.docx"
MANUSCRIPT_DIR = OUT_DIR / "manuscript"
FIG_DIR = OUT_DIR / "figures"
TABLES_DIR = OUT_DIR / "tables"
EXP_HARM_DIR = OUT_DIR / "experiments" / "harmonized_nested_cv"
MANUSCRIPT_DIR.mkdir(parents=True, exist_ok=True)


def fmt_id(val: float, digits: int = 4, signed: bool = False) -> str:
    fmt = f"{val:+.{digits}f}" if signed else f"{val:.{digits}f}"
    return fmt.replace(".", ",")

DOCX_OUT = MANUSCRIPT_DIR / "Artikel_Ilmiah_UAS_Final.docx"
MD_OUT = MANUSCRIPT_DIR / "Artikel_Ilmiah_UAS_Final.md"


# =============================================================================
# 1. VERIFIED MANUSCRIPT CONTENT (SINGLE SOURCE OF TRUTH)
# =============================================================================

TITLE = (
    "Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron "
    "untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama"
)

AUTHOR_LINE_KONSTELASI = "F Hifziansyah"  # KONSTELASI P058: initial without period + surname, followed by *1 superscript
AFFILIATION_TEXT = (
    "Program Studi Informatika, Universitas Islam Negeri Sultan Maulana Hasanuddin Banten, "
    "Serang, Indonesia"
)
EMAIL_TEXT = "241730042.fadlihifziansyah@uinbanten.ac.id"

ABSTRAK_ID = (
    "Putus studi mahasiswa menurunkan efisiensi perguruan tinggi, sedangkan model peringatan dini berisiko mengalami "
    "kebocoran waktu bila menyertakan nilai semester lanjut. Penelitian ini membandingkan diskriminasi, kalibrasi, "
    "stabilitas validasi internal, waktu pelatihan, dan keterjelasan Regresi Logistik, pohon keputusan, *Random Forest*, "
    "*Gradient Boosting*, serta *Multilayer Perceptron* (*MLP*) pada UCI ID 697 (4.424 mahasiswa) untuk target biner "
    "*Dropout* (1.421) lawan gabungan *Graduate* (2.209) dan *Enrolled* (794) memakai 28 fitur akhir Semester Pertama. "
    "Evaluasi *Development Set* (3.539 observasi) memisahkan validasi silang berstrata lima lipatan utama (*5×3 "
    "Nested-CV* khusus pohon) dari protokol tambahan *5×3 Nested-CV* lima keluarga. Pada validasi utama, *Gradient "
    "Boosting* meraih rata-rata *Average Precision* (*AP*) 0,8226 ± 0,0229 dan Regresi Logistik (*C*=0,3) meraih "
    "0,8219 ± 0,0218 (selisih +0,0008 tanpa uji inferensial), mengungguli *Random Forest* (0,8145 ± 0,0107), *MLP* "
    "(0,7939 ± 0,0127), serta pohon tunggal (0,7492 ± 0,0232). Berdasarkan bukti *Development Set*, Regresi Logistik "
    "(*C*=0,3) dipertahankan sebagai acuan karena kompromi *AP*, *calibration slope* 0,9817 (*Brier* 0,1198; *ECE-10* "
    "0,0165), celah *Train-CV* terkecil model pembelajar, *fit* tunggal 22,2 kali lebih cepat, dan keterjelasan. "
    "Terpisah dari seleksi, evaluasi deskriptif partisi uji historis (885 observasi) mencatat *AP* 0,8328. Keterbatasan "
    "utama mencakup pemakaian ulang partisi historis, ketiadaan validasi eksternal/temporal, dan 65,79%–83,33% positif "
    "palsu *Enrolled* tersensor kanan."
)

KATA_KUNCI_ID = (
    "prediksi dini dropout; regresi logistik; ansambel pohon; multilayer perceptron; pembelajaran mesin pendidikan"
)

ABSTRACT_EN = (
    "University dropout lowers educational efficiency, while early-warning models risk temporal leakage when "
    "later-semester grades enter early predictions. This study compares discrimination, calibration, internal validation "
    "stability, single-fit runtime, and interpretability across Logistic Regression, Decision Trees, Random Forest, "
    "Gradient Boosting, and Multilayer Perceptron (MLP) on UCI ID 697 (4,424 students), predicting binary Dropout "
    "(1,421) versus combined Graduate (2,209) and Enrolled (794) from 28 first-semester features. Development-set "
    "evaluation (3,539 observations) separates primary five-fold stratified cross-validation (5x3 Nested-CV for tuned "
    "trees) from a supplementary uniform 5x3 Nested-CV protocol across five families. In primary cross-validation, "
    "Gradient Boosting reached 0.8226 ± 0.0229 mean Average Precision (AP) and Logistic Regression (C=0.3) reached "
    "0.8219 ± 0.0218 (+0.0008 descriptive margin without inferential testing), ahead of Random Forest (0.8145 ± 0.0107), "
    "MLP (0.7939 ± 0.0127), and Decision Trees (0.7492 ± 0.0232). From development-set evidence, Logistic Regression "
    "(C=0.3) is retained as the reference model for balancing AP, calibration slope (0.9817; Brier 0.1198; ECE-10 "
    "0.0165), smallest learner train-validation gap, 22.2-fold faster single-fit runtime, and interpretability. "
    "Separately, descriptive evaluation on a previously used historical test partition (885 observations, excluded from "
    "selection) yielded 0.8328 AP. Limitations include historical test reuse, absent external/temporal validation, and "
    "right-censored Enrolled students causing 65.79%–83.33% of false positives."
)

KEYWORDS_EN = (
    "early dropout prediction; logistic regression; tree ensembles; multilayer perceptron; educational data mining"
)


# Note on markup inside paragraphs: *italic* segments are parsed into italic runs automatically!
PENDAHULUAN_PARAS = [
    (
        "Putus studi (*dropout*) pada jenjang pendidikan tinggi menimbulkan kerugian sosial-ekonomi bagi mahasiswa serta "
        "menurunkan efisiensi pengelolaan sumber daya akademik perguruan tinggi [1], [2]. Pencegahan putus studi menuntut "
        "identifikasi risiko sedini mungkin karena pendampingan belajar dan konseling akademik paling efektif diberikan "
        "sebelum mahasiswa terputus dari perkuliahan tahun kedua [2], [3]. Tinjauan sistematis Duro, Gomes, Correia, "
        "Borges, dan Bernardino [4] atas 61 studi prediksi *dropout* perguruan tinggi periode 2018–2025 menunjukkan bahwa "
        "model pembelajaran mesin tradisional seperti *Random Forest*, Regresi Logistik, pohon keputusan, dan *Gradient "
        "Boosting* tetap mendominasi rekam akademik terstruktur karena berkinerja kuat sekaligus lebih mudah dijelaskan "
        "dibandingkan arsitektur *deep learning*, namun mayoritas penelitian masih bertumpu pada metrik akurasi agregat di "
        "satu institusi serta jarang mengintegrasikan audit keadilan demografis dan tata kelola operasional skor risiko."
    ),
    (
        "Prediksi risiko *dropout* pada horizon akhir Semester Pertama telah diteliti secara aktif di berbagai konteks "
        "universitas. Berens, Schneider, Görtz, Oster, dan Burghoff [5] serta Kemper, Vorhoff, dan Wigger [6] pada "
        "universitas di Jerman, diikuti Fernández-García, Preciado, Melchor, Rodríguez-Echeverría, Conejero, dan "
        "Sánchez-Figueroa [7] di Spanyol, menunjukkan bahwa masuknya hasil ujian semester pertama meningkatkan daya "
        "pemisahan mahasiswa bertahan dan putus studi secara tajam dengan selisih akurasi yang tipis antara model linear "
        "dan pohon. Terbaru, Curbani, Zanella, dan Zibetti [8] membandingkan prediksi pada tahap pra-pendaftaran, akhir "
        "Semester Pertama, dan akhir Semester Ketiga terhadap 4.394 mahasiswa teknik di Brasil dengan validasi "
        "*out-of-time* pada kohort mendatang serta penyesuaian ambang klasifikasi; capaian Semester Pertama terbukti "
        "memberi lonjakan akurasi utama dibanding pra-pendaftaran sementara tambahan data Semester Ketiga hanya memberi "
        "kenaikan moderat, dengan *Random Forest* unggul konsisten di kohort teknik tersebut. Pola peran vital indikator "
        "tahun pertama juga dilaporkan Vaarma dan Li [9] di Finlandia serta Huynh-Cam, Chen, dan Lu [10]. Sebaliknya, "
        "pada dataset multi-program studi 4.424 mahasiswa di *Polytechnic Institute of Portalegre*, Portugal yang "
        "dirintis Martins, Tolledo, Machado, Baptista, dan Realinho [11] serta dideskripsikan Realinho, Machado, Baptista, "
        "dan Martins [12], analisis kepentingan fitur dasar atas seluruh 36 atribut justru didominasi variabel kelulusan "
        "dan nilai Semester Kedua serta status pembayaran biaya kuliah (`Tuition fees up to date`) tanpa cap waktu "
        "pencatatan. Selain itu, studi komparatif Villar dan de Andrade [13] pada dataset Portalegre yang sama menguji "
        "pohon keputusan, *SVM*, *Random Forest*, dan berbagai algoritma *boosting* dengan *SMOTE* serta *Optuna* pada "
        "klasifikasi tiga kelas, tetapi meniadakan Regresi Logistik karena kekhawatiran multikolinearitas tanpa "
        "regularisasi dan tidak membatasi prediktor pada titik waktu akhir Semester Pertama."
    ),
    (
        "Pada data tabular pendidikan berukuran sedang dengan gabungan fitur numerik dan pengodean *one-hot* kategorikal, "
        "peningkatan kompleksitas nonlinier tidak otomatis mengungguli model linear berpenalti *L2*. Pohon keputusan "
        "tunggal menawarkan aturan bercabang yang transparan tetapi berisiko tinggi menghafal derau pelatihan; Breiman [14] "
        "menekan varians tersebut melalui *Random Forest* (*bagging*), sedangkan Friedman [15] mengoreksi galat residual "
        "secara bertahap melalui *Gradient Boosting*. Meskipun demikian, Arévalo-Cordovilla dan Peña [16] pada 2.225 "
        "mahasiswa teknik menunjukkan bahwa penggabungan ansambel bertingkat (*stacking*) yang lebih kompleks justru "
        "dapat menurunkan stabilitas dan kinerja dibanding pembelajar dasar ketika nilai akademik awal mendominasi sinyal "
        "prediksi. Tolok ukur data tabular oleh Shwartz-Ziv dan Armon [17], Grinsztajn, Oyallon, dan Varoquaux [18], "
        "serta survei Borisov, Leemann, Seßler, Haug, Pawelczyk, dan Kasneci [19] turut mengonfirmasi bahwa *Multilayer "
        "Perceptron* (*MLP*) kerap tertinggal dari model berbasis pohon maupun model klasik pada fitur heterogen akibat "
        "invariansi rotasi dan biaya penyetelan yang lebih sensitif."
    ),
    (
        "Validitas perbandingan antarmodel juga menuntut disiplin isolasi data, kalibrasi probabilitas, dan kepekaan "
        "terhadap penyensoran label. Kapoor dan Narayanan [20] menegaskan bahwa kebocoran prapemrosesan di luar lipatan "
        "latih, kebocoran waktu, dan pemakaian ulang himpunan uji merusak validitas klaim pembelajaran mesin, sedangkan "
        "Hidayat, Afuan, dan Jannah [21] membuktikan bahwa validasi silang acak menggelembungkan *PR-AUC* dibanding "
        "validasi temporal antarkohort (*Leave-One-Cohort-Out*) sekaligus menunjukkan kerentanan target biner terhadap "
        "mahasiswa yang masih aktif secara administratif. Vabalas, Gowen, Poliakoff, dan Casson [22] menuntut *Nested "
        "Cross-Validation* agar pencarian *hyperparameter* tidak membocorkan lipatan evaluasi, sementara Saito dan "
        "Rehmsmeier [23] merekomendasikan kurva *Precision-Recall* serta *Average Precision* (*AP*) pada kelas timpang. "
        "Di luar daya pemeringkatan, skor risiko untuk keputusan pendampingan perlu dinilai kalibrasinya melalui *Brier "
        "Score*, galat kalibrasi terbin (*ECE*), serta kemiringan kalibrasi [24], dapat dijelaskan kepada dosen wali [25], "
        "diaudit kesenjangan subkelompoknya [26], dan memperhitungkan batas jendela pengamatan tersensor sebagaimana "
        "dibedakan Gutierrez-Pachas, Garcia-Zanabria, Cuadros-Vargas, Camara-Chavez, dan Gomez-Nieto [27] antara "
        "klasifikasi statis dan analisis kesintasan."
    ),
    (
        "Sintesis pustaka tersebut memperlihatkan bahwa kesenjangan penelitian ini bukan terletak pada klaim bahwa "
        "prediksi akhir Semester Pertama belum pernah dilakukan, melainkan pada kebutuhan evaluasi komparatif yang "
        "mengintegrasikan pembatasan ketat 28 fitur akhir Semester Pertama, pengujian kembali Regresi Logistik "
        "terregularisasi *L2* bersama pohon tunggal, ansambel pohon, dan *MLP*, kalibrasi probabilitas, serta diagnosis "
        "penyensoran kanan pada dataset multi-program UCI ID 697 [12], [13]. Berbeda dari kohort longitudinal Curbani "
        "*et al.* [8] dan Hidayat *et al.* [21] yang memuat tahun angkatan untuk validasi *out-of-time*, dataset publik "
        "UCI ID 697 tidak menyediakan penanda kohort dan menyisakan 17,95% mahasiswa berstatus *Enrolled* pada batas "
        "durasi studi normal [12], [27]. Oleh karena itu, penelitian ini bertujuan untuk: (1) membandingkan diskriminasi, "
        "kalibrasi *out-of-fold* (*Brier*, *ECE-10*, *slope*, *intercept*), stabilitas validasi internal, dan waktu "
        "*single-fit* antara *baseline* proporsi kelas, Regresi Logistik *L2*, pohon keputusan, *Random Forest*, "
        "*Gradient Boosting*, serta *MLP* pada 28 fitur akhir Semester Pertama di *Development Set* melalui dua protokol "
        "validasi silang yang dipisahkan secara eksplisit; (2) menentukan apakah model nonlinier kompleks memberi "
        "keunggulan yang konsisten atas Regresi Logistik dalam pemilihan model berbasis *Development Set* tanpa memakai "
        "skor partisi uji historis; dan (3) mengaudit pola kesalahan terkait penyensoran kanan *Enrolled*, ketidakpastian "
        "subkelompok demografis dengan selang kepercayaan Wilson 95%, serta sensitivitas populasi tanpa *Enrolled*."
    ),
]


METODE_SECTIONS = [
    (
        "2.1. Sumber Data, Karakteristik Populasi, dan Definisi Target",
        [
            (
                "Penelitian ini menerapkan desain eksperimen komparatif kuantitatif menggunakan dataset publik *Predict Students' "
                "Dropout and Academic Success* dari UCI Machine Learning Repository (ID 697, lisensi *CC BY 4.0*) [12], [28]. Data "
                "dikumpulkan dari catatan administratif dan akademik mahasiswa program sarjana lintas delapan bidang studi (agronomi, "
                "desain, pendidikan, keperawatan, jurnalistik, manajemen, layanan sosial, dan teknologi) pada *Polytechnic Institute "
                "of Portalegre*, Portugal [12]. Pemeriksaan integritas berkas mentah (`dataset-asli.csv`, *hash* SHA-256 LF "
                "`19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`) mengonfirmasi 4.424 baris observasi dan 37 kolom "
                "asli tanpa nilai hilang (*missing value* = 0) serta tanpa duplikasi baris identik. Satu karakter tab bawaan pada "
                "ujung nama kolom `Daytime/evening attendance` dinormalisasi di memori saat pemuatan tanpa memodifikasi berkas mentah. "
                "Audit variabel makroekonomi (`Unemployment rate`, `Inflation rate`, dan `GDP`) mencatat tepat sepuluh kombinasi unik "
                "nilai indikator ekonomi, tetapi sumber publik tidak menyertakan nomor induk mahasiswa maupun tahun pendaftaran "
                "eksplisit sehingga pemisahan *out-of-time* antarkohort [8], [21] tidak dapat dibentuk dan setiap baris diperlakukan "
                "sebagai satu unit analisis mahasiswa."
            ),
            (
                "Kolom sasaran asli (`Target`) mencatat status akademik pada akhir durasi normal program studi (tiga tahun, atau "
                "empat tahun untuk keperawatan) [12], terdiri atas *Graduate* sebanyak 2.209 mahasiswa (49,93%), *Dropout* sebanyak "
                "1.421 mahasiswa (32,12%), dan *Enrolled* sebanyak 794 mahasiswa (17,95%) sebagaimana divisualisasikan pada gambar "
                "1(a). Sesuai tujuan deteksi dini risiko putus studi, target dipetakan ke dalam klasifikasi biner dengan "
                "`label_dropout = 1` untuk *Dropout* (32,12%) dan `label_dropout = 0` untuk gabungan *Graduate* serta *Enrolled* "
                "(67,88%). Penggabungan tersebut mengandung batasan metodologis berupa penyensoran kanan (*right-censoring*) [27] "
                "karena mahasiswa *Enrolled* masih terdaftar aktif melampaui durasi normal tanpa kepastian apakah kelak lulus atau "
                "berhenti. Sebagaimana tampak pada gambar 1(b), median mata kuliah lulus Semester Pertama (`Curricular units 1st sem "
                "(approved)`) pada kelompok *Enrolled* berada di antara *Dropout* (median 2 mata kuliah) dan *Graduate* (median 6 mata "
                "kuliah). Oleh karena itu, model memprediksi status *Dropout* tercatat lawan bukan-*Dropout* hingga batas jendela "
                "pengamatan institusi, bukan memprediksi kepastian kelulusan akhir."
            ),
        ],
        "FIG1",
    ),
    (
        "2.2. Pembatasan Fitur Akhir Semester Pertama dan Pipeline Prapemrosesan",
        [
            (
                "Titik waktu operasional prediksi ditetapkan tepat setelah nilai Semester Pertama diumumkan dan sebelum perkuliahan "
                "Semester Kedua dimulai. Berdasarkan audit kronologis atas seluruh 37 kolom dataset pada tabel 1, enam kolom capaian "
                "akademik Semester Kedua dikeluarkan seluruhnya karena belum terbentuk pada titik prediksi, meskipun pada analisis "
                "seluruh atribut oleh Realinho *et al.* [12] fitur Semester Kedua mendominasi peringkat kepentingan permutasi. Dua "
                "variabel administratif pembayaran biaya kuliah (`Debtor` dan `Tuition fees up to date`) juga dikeluarkan secara "
                "konservatif karena dokumentasi sumber data tidak mencantumkan cap waktu apakah status pembayaran direkam pada akhir "
                "Semester Pertama atau diperbarui hingga tahun-tahun berikutnya [12], [28]. Eksklusi kedelapan variabel tersebut "
                "bertujuan menekan risiko *temporal data leakage* [20], bukan mengasumsikan faktor finansial tidak relevan."
            ),
            (
                "Penyaringan tersebut menyisakan tepat 28 fitur prediktor yang sah secara kronologis, terdiri atas 13 fitur numerik "
                "(usia saat masuk, nilai masuk, nilai kualifikasi sebelumnya, urutan pilihan pendaftaran, enam indikator beban dan "
                "capaian mata kuliah Semester Pertama, serta tiga indikator makroekonomi), 6 fitur biner berkode `{0, 1}` (jenis "
                "kelamin, waktu kuliah siang/malam, status pindahan, kebutuhan khusus pendidikan, penerima beasiswa, dan mahasiswa "
                "internasional), serta 9 fitur kategorikal nominal berkode bilangan bulat tak berurutan (status pernikahan, jalur "
                "pendaftaran, program studi, kualifikasi sebelumnya, kewarganegaraan, serta pendidikan dan pekerjaan orang tua). "
                "Untuk mencegah kesalahan perlakuan kode kategori nominal sebagai besaran berurutan sekaligus mengisolasi statistik "
                "transformasi per lipatan, seluruh prapemrosesan dibungkus di dalam `Pipeline` dan `ColumnTransformer` pada "
                "`scikit-learn` [29]. Cabang numerik menerapkan `SimpleImputer(strategy='median')` diikuti `StandardScaler()`; cabang "
                "biner menerapkan `SimpleImputer(strategy='most_frequent')` tanpa penskalaan ulang; sedangkan cabang kategorikal "
                "nominal menerapkan `SimpleImputer(strategy='most_frequent')` diikuti `OneHotEncoder(handle_unknown='ignore', "
                "sparse_output=False)`. Transformasi ini menghasilkan matriks 228 fitur pada *Development Set* (13 numerik, 6 biner, "
                "dan 209 indikator *one-hot* nominal) yang seluruh parameternya dipelajari khusus dari lipatan latih."
            ),
        ],
        "TBL1",
    ),
    (
        "2.3. Pembagian Data, Kandidat Model Lintas Keluarga, dan Dua Protokol Validasi Silang",
        [
            (
                "Dataset dibagi secara berstrata terhadap label tiga kelas asli menggunakan benih acak terkunci (`SEED = 42`) menjadi "
                "80% *Development Set* (`n = 3.539`; 1.137 *Dropout* [32,13%], 1.767 *Graduate*, 635 *Enrolled*) serta 20% partisi "
                "uji (`n = 885`; 284 *Dropout* [32,09%], 442 *Graduate*, 159 *Enrolled*). Indeks partisi `n = 885` tersebut pernah "
                "dievaluasi pada tahap eksplorasi awal proyek (penentuan ambang linear P11 dan pencarian awal kandidat regularisasi "
                "`C = 0,3` pada P12), sehingga konfigurasi `LogisticRegression (C = 0,3)` tidak diklaim sejak awal bebas dari "
                "keterlibatan partisi uji. Untuk menjaga integritas seleksi pada tahap penelitian ini, seluruh perbandingan model, "
                "kalibrasi probabilitas, *benchmark* waktu, dan keputusan pemilihan model acuan ditetapkan murni berdasarkan bukti "
                "*Development Set* (`n = 3.539`), sedangkan hasil pada partisi `n = 885` tidak digunakan sebagai alasan pemilihan "
                "model dan hanya dilaporkan terpisah sebagai evaluasi deskriptif historis [20]. Validasi eksternal pada institusi "
                "baru belum dilakukan karena ketiadaan dataset kohort pembanding."
            ),
            (
                "Evaluasi internal pada *Development Set* (`n = 3.539`) memisahkan dua protokol secara tegas. Pertama, protokol utama "
                "`StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` menguji sepuluh konfigurasi pada lipatan luar identik: "
                "(1) `DummyClassifier(strategy='prior')`; (2) `LogisticRegression` berpenalti *L2* (`C = 1,0` bawaan serta `C = 0,3` "
                "konfigurasi tetap ber-provenance P12, `lbfgs`, `max_iter = 2000`, untuk menguji apakah regularisasi *L2* mampu "
                "menangani kolinearitas fitur yang membuat Villar dan de Andrade [13] meniadakan model linear); (3) pohon keputusan "
                "`DecisionTreeClassifier` bawaan dan varian *5×3 Nested-CV* (`inner 3-fold StratifiedKFold`, `GridSearchCV` "
                "berorientasi *AP* atas 24 kombinasi `max_depth` `{3, 4, 5, 6, 8, None}` × `min_samples_leaf` `{5, 10, 20, 40}`); "
                "(4) *Random Forest* [14] bawaan (`n_estimators = 200`) dan *5×3 Nested-CV* 18 kombinasi (`max_depth` `{8, 12, None}` "
                "× `leaf` `{2, 5, 10}` × `max_features` `{'sqrt', 0,3}`); (5) *Gradient Boosting* [15] bawaan dan *5×3 Nested-CV* 24 "
                "kombinasi (`n_estimators` `{100, 200}` × `learning_rate` `{0,05, 0,1}` × `max_depth` `{2, 3, 4}` × `leaf` `{5, 15}`); "
                "serta (6) `MLPClassifier` konfigurasi tetap satu lapisan tersembunyi 32 neuron *ReLU* (`adam`, `alpha = 0,0001`, "
                "`batch_size = 200`, `early_stopping = True`, `validation_fraction = 0,10`), dengan catatan 10% fraksi validasi "
                "internalnya dipisahkan setelah penskalaan lipatan latih luar. Kedua, dijalankan protokol tambahan *Harmonized 5×3 "
                "Nested Cross-Validation* (`SEED = 42`, *Pipeline* dan metrik *AP* seragam) pada lima keluarga sekaligus: Regresi "
                "Logistik (6 kandidat `C` `{0,03..10,0}` guna menguji ulang pemilihan `C = 0,3` murni di dalam *Development Set*), "
                "`DecisionTree` (24 kandidat), `RandomForest` (18 kandidat), `GradientBoosting` (24 kandidat), serta `MLP` tanpa "
                "*early stopping* (8 kandidat `{(32,), (64,)}` × `{1e-4..0,1}`, `max_iter = 300`) [22]. Protokol kedua ini menyamakan "
                "struktur validasi bersarang, tetapi tetap memiliki anggaran jumlah kandidat yang berbeda antarkeluarga."
            ),
        ],
        None,
    ),
    (
        "2.4. Metrik Evaluasi, Kalibrasi, Interpretabilitas, Audit Subkelompok, dan Reproduksibilitas",
        [
            (
                "Mengingat prevalensi *Dropout* sebesar 32,12%, metrik primer ditetapkan pada *Average Precision* (*AP*) tanpa "
                "interpolasi optimistis [23] sesuai persamaan (1), didampingi pemeriksaan kualitas probabilitas *out-of-fold* (*OOF*) "
                "pada *Development Set* melalui *Brier Score* (*BS*) pada persamaan (2), *Expected Calibration Error* 10-bin "
                "(*ECE-10*), serta *calibration slope* dan *calibration intercept* dari regresi kalibrasi logistik [24]:"
            ),
            "EQ1",
            (
                "dengan *R*~*k*~ dan *P*~*k*~ menyatakan *Recall* serta *Precision* pada ambang ke-*k* (*R*~0~ = 0), dan:"
            ),
            "EQ2",
            (
                "Metrik pendamping mencakup *ROC-AUC* serta metrik klasifikasi pada ambang evaluasi operasional 0,50 (*Precision*, "
                "*Recall*, *Specificity*, *F1-score*, *Accuracy*, dan *Balanced Accuracy*). Keterjelasan model linear diperiksa dari "
                "bobot *log-odds* (*beta*) pada *Development Set* secara asosiatif non-kausal [25]. Ketidakpastian audit subkelompok "
                "demografis dihitung memakai selang kepercayaan Wilson 95% (`z = 1,96`) [30] pada persamaan (3) dengan ambang bukti "
                "minimum `SCREENING_OK` (`n >= 50`, `n_pos >= 30`, `n_neg >= 30`) lawan `INSUFFICIENT_EVIDENCE` [26]:"
            ),
            "EQ3",
            (
                "Sebagai pemeriksaan tambahan terhadap penyensoran kanan [27], dijalankan analisis sensitivitas eksploratif *Nested-CV* "
                "tanpa kelas *Enrolled* (`n_dev = 2.904`, `n_test = 726`). *Benchmark* waktu *fitting* estimator tunggal berulang 5 kali "
                "(`n_jobs = 1`) diisolasi murni pada sub-split 80/20 di dalam *Development Set* (`n_fit = 2.831`, `n_pred = 708`, nol "
                "akses *Test Set*) menggunakan `AMD Ryzen 7 7435HS` (Windows 11, `Python 3.14.5`, `scikit-learn 1.9.1`), dan "
                "diverifikasi melalui 6 pengujian unit `pytest` serta pemeriksa paritas numerik ketat."
            ),
        ],
        None,
    ),
]


HASIL_SECTIONS = [
    (
        "3.1. Perbandingan Kinerja Validasi Silang, Kalibrasi, Stabilitas, dan Waktu Komputasi",
        [
            (
                "Hasil perbandingan sepuluh konfigurasi pada protokol utama `5-fold StratifiedKFold` di *Development Set* (`n = 3.539`; "
                "hanya tiga model pohon ter-tuning yang memakai *5×3 Nested-CV*) dirangkum pada tabel 2 dan gambar 2. *Baseline* "
                "`DummyClassifier (prior)` mencatat *Mean CV AP* 0,3213 ± 0,0007, *ROC-AUC* 0,5000, dan *Brier Score* 0,2181 sesuai "
                "prevalensi positif *Development Set*. Kesembilan konfigurasi pembelajar melampaui *baseline* di seluruh lipatan, "
                "tetapi memperlihatkan perbedaan tajam pada kecenderungan *overfitting*, kalibrasi probabilitas, dan biaya waktu."
            ),
            (
                "Pada model pohon tunggal, `DecisionTree (default)` tanpa batas kedalaman mengalami *overfitting* ekstrem dengan "
                "*Mean Train AP* 1,0000 dan penurunan *Mean CV AP* ke 0,5164 ± 0,0213 (*gap* +0,4836) serta *Brier Score* 0,2359 yang "
                "lebih buruk daripada `DummyClassifier`. Penyetelan `DecisionTree (Nested-CV)` (`max_depth` terpilih 8 hingga `None`, "
                "`min_samples_leaf` 20 atau 40) menekan *gap* menjadi +0,0803 dan menaikkan *Mean CV AP* ke 0,7492 ± 0,0232 "
                "(*ROC-AUC* 0,8334 ± 0,0202; *Brier* 0,1414), namun tetap terendah di antara model ter-tuning karena pembelahan "
                "ortogonal pohon tunggal terpecah pada matriks 228 fitur *one-hot*. Agregasi ansambel memperbaiki kinerja pohon secara "
                "substansial: `RandomForest (default, n = 200)` mencapai *Mean CV AP* 0,8075 ± 0,0085 (*gap* +0,1925) dan "
                "`RandomForest (Nested-CV)` meningkat ke 0,8145 ± 0,0107 (*ROC-AUC* 0,8726 ± 0,0133; *Brier* 0,1237; *gap* +0,1404). "
                "Simpangan baku *CV AP* `RandomForest (Nested-CV)` sebesar 0,0107 merupakan yang terkecil di antara tiga konfigurasi "
                "pohon yang menjalani *Nested-CV* pada protokol utama (dibanding `DecisionTree` 0,0232 dan `GradientBoosting` 0,0229), "
                "walaupun `RandomForest` bawaan memiliki simpangan baku lebih rendah (0,0085) ketika seluruh konfigurasi pembelajar "
                "diperhitungkan."
            ),
            (
                "Peringkat rata-rata *CV AP* tertinggi dicapai `GradientBoosting (Nested-CV)` sebesar 0,8226 ± 0,0229 (*ROC-AUC* "
                "0,8793 ± 0,0178; *F1* 0,7184), disusul sangat rapat oleh `LogisticRegression (C = 0,3)` sebesar 0,8219 ± 0,0218 "
                "(*ROC-AUC* 0,8792 ± 0,0156; *F1* 0,7137) dan `LogisticRegression (C = 1,0)` sebesar 0,8220 ± 0,0233, sedangkan "
                "`MLPClassifier ((32,) ReLU, ES)` mencatat 0,7939 ± 0,0127. Pemeriksaan berpasangan per lipatan pada tabel 3 "
                "menunjukkan selisih rata-rata `GradientBoosting` atas `LogisticRegression (C = 0,3)` hanya +0,0008 ± 0,0133 poin "
                "*AP*, jauh lebih kecil daripada simpangan baku antar-lipatan masing-masing model; `GradientBoosting` unggul pada 2 "
                "dari 5 lipatan sementara `LogisticRegression` unggul pada 3 dari 5 lipatan, dan `RandomForest` maupun `MLP` hanya "
                "unggul pada 1 dari 5 lipatan. Karena lipatan validasi silang saling berbagi data latih dan uji inferensial formal "
                "tidak dilakukan, selisih +0,0008 tersebut tidak membuktikan keunggulan statistik salah satu model [22]. Pada protokol "
                "tambahan *Harmonized 5×3 Nested-CV* (6 hingga 24 kandidat per keluarga), pencarian internal di *Development Set* "
                "memilih `C = 0,3` pada 4 dari 5 lipatan luar untuk Regresi Logistik (*Mean CV AP* 0,8216 ± 0,0219 vs `GradientBoosting` "
                "0,8226 ± 0,0229). Sebaliknya, `MLP` tanpa *early stopping* mencapai batas `max_iter = 300` di seluruh lipatan "
                "(`MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING`, 120 peringatan kandidat dalam dan 5 *refit* luar = 125 peringatan), "
                "mengalami *overfitting* (*Train AP* 0,9955; *CV AP* 0,7898 ± 0,0195; *Brier* 0,1437), serta berbeda mekanisme dari "
                "`MLP (ES)` utama yang berhenti melalui validasi internal pada 24–35 iterasi (`EARLY_STOPPING_TRIGGERED`, 0 peringatan)."
            ),
            (
                "Evaluasi kualitas kalibrasi *out-of-fold* pada *Development Set* (gambar 5(a)) memperlihatkan pertukaran yang "
                "seimbang antara kedua kandidat teratas, sehingga Regresi Logistik tidak diklaim unggul pada seluruh metrik kalibrasi: "
                "`GradientBoosting` menghasilkan *Brier Score* (0,1194 lawan 0,1198) serta *ECE-10* (0,0121 lawan 0,0165) sedikit lebih "
                "rendah, sedangkan `LogisticRegression (C = 0,3)` memiliki *calibration slope* (0,9817 lawan 1,0682) dan *calibration "
                "intercept* (-0,0128 lawan +0,0527) yang lebih dekat ke garis kalibrasi ideal `(1, 0)` [24] (bandingkan *slope* "
                "`RandomForest` 1,0973, `MLP` 1,0948, dan `DecisionTree` 0,3551). Di antara kesembilan model pembelajar prediktif "
                "(di luar `DummyClassifier` konstan yang tidak mempelajari hubungan fitur), `LogisticRegression (C = 0,3)` mencatat "
                "celah *Train–CV AP* paling kecil (+0,0256 lawan +0,0555 pada `GradientBoosting`). Pada *Development-only timing "
                "benchmark* (`n_fit = 2.831, n_pred = 708`, 5 ulangan, `n_jobs = 1`), median waktu *fitting* satu estimator "
                "`LogisticRegression (C = 0,3)` tercatat 0,1238 detik (0,123814 detik), atau 22,2 kali lebih cepat daripada median "
                "*fitting* satu estimator `GradientBoosting` sebesar 2,7504 detik (2,750431 detik), 11,0 kali lebih cepat dari "
                "`RandomForest` (1,3562 detik), dan 5,4 kali lebih cepat dari `MLP` (0,6655 detik); angka ini mengukur satu kali "
                "*fitting* estimator pada perangkat uji dan bukan total waktu pencarian *Nested-CV*. Secara asosiatif non-kausal "
                "(gambar 5(b)), bobot *log-odds* terbesar berasal dari jumlah mata kuliah lulus Semester Pertama (`beta = -2,3337`, "
                "*OR* 0,0969), mata kuliah diambil (`beta = +0,8832`), mata kuliah diakui (`beta = +0,6997`), dan penerima beasiswa "
                "(`beta = -0,5770`). Murni berdasarkan bukti *Development Set* tersebut, `LogisticRegression (C = 0,3)` dipertahankan "
                "sebagai model acuan karena kompromi antara daya diskriminasi, kemiringan kalibrasi, celah generalisasi internal, "
                "efisiensi *fitting*, dan keterjelasan parameter bagi dosen wali [25], bukan sebagai pemenang universal di semua metrik."
            ),
        ],
        ("TBL2", "FIG2", "TBL3", "FIG5"),
    ),
    (
        "3.2. Perbandingan Deskriptif pada Partisi Uji Historis (n = 885)",
        [
            (
                "Setelah keputusan pemilihan model acuan dikunci dari *Development Set* (`n = 3.539`, dengan parameter *refit* "
                "`DecisionTree` `depth=None, leaf=40`; `RandomForest` `depth=None, max_features=0,3, leaf=5`; `GradientBoosting` "
                "`n_est=200, lr=0,1, depth=2, leaf=15`), keenam perwakilan dievaluasi pada partisi uji historis (`n = 885`, tabel 4 "
                "dan gambar 3). Karena partisi ini pernah dievaluasi pada eksplorasi P11–P12, skor pada bagian ini sama sekali tidak "
                "digunakan untuk memilih model dan hanya disajikan sebagai perbandingan deskriptif historis, bukan *blind test* "
                "independen maupun validasi eksternal."
            ),
            (
                "Pola deskriptif pada partisi uji historis konsisten dengan temuan *Development Set*. `LogisticRegression (C = 0,3)` "
                "mencatat *AP* 0,8328 (di atas `DummyClassifier` 0,3209), *ROC-AUC* 0,8938, *Recall* 0,6338, *F1-score* 0,7171, dan "
                "*Brier Score* 0,1161 (*Precision* 0,8257, *Specificity* 0,9368, *Accuracy* 0,8395, *Balanced Accuracy* 0,7853), "
                "sedangkan *Precision* (0,8500) dan *Specificity* (0,9501) tertinggi dicapai `MLPClassifier` yang lebih konservatif "
                "menandai kasus positif. Nilai *AP* model pembanding berturut-turut adalah `MLP` (0,8237), `GradientBoosting` "
                "(0,8212), `RandomForest` (0,7926), dan `DecisionTree` (0,7630), dengan matriks kebingungan Regresi Logistik gambar "
                "3(c) sebesar `TP = 180`, `FP = 38`, `TN = 563`, dan `FN = 104` (selisih verifikasi manual `<= 1,11e-16`)."
            ),
        ],
        ("TBL4", "FIG3"),
    ),
    (
        "3.3. Analisis Kesalahan Lintas Keluarga Model dan Penyensoran Kanan Kelas Enrolled",
        [
            (
                "Analisis kesalahan pada tabel 4 dan empat studi kasus anonim pada tabel 5 memperlihatkan pola kesalahan yang "
                "ditemukan pada model linear, pohon keputusan, ansambel pohon, dan jaringan saraf, khususnya konsentrasi positif "
                "palsu (*False Positive*) pada kelompok *Enrolled*. Pada `LogisticRegression (C = 0,3)`, sebanyak 25 dari 38 positif "
                "palsu (65,79%) berasal dari 159 mahasiswa *Enrolled* (*False Positive Rate* 15,72%; selang kepercayaan Wilson 95% "
                "`[10,88%; 22,18%]`), sedangkan pada 442 mahasiswa *Graduate* hanya terjadi 13 positif palsu (*FPR* 2,94%; `[1,73%; "
                "4,97%]`). Dominasi positif palsu dari kelompok *Enrolled* juga teramati dengan besaran yang bervariasi pada keluarga "
                "model lain, yakni 40 dari 54 kasus (74,07%) pada `DecisionTree`, 38 dari 49 kasus (77,55%) pada `RandomForest`, 35 "
                "dari 42 kasus (83,33%) pada `GradientBoosting`, dan 23 dari 30 kasus (76,67%) pada `MLPClassifier`. Analisis "
                "kesalahan ini mendeskripsikan pola kegagalan empiris pada ruang fitur Semester Pertama dan tidak dimaksudkan sebagai "
                "pembuktian lengkap atas mekanisme internal setiap algoritma nonlinier."
            ),
            (
                "Tabel 5 menunjukkan bahwa kelima keluarga algoritma menghasilkan arah prediksi serupa pada profil ekstrem, namun "
                "tidak menghasilkan pola kesalahan yang identik pada kasus perbatasan. Pada kasus `#801` (negatif palsu), mahasiswa "
                "tercatat *Dropout* pada akhir jendela pengamatan meskipun melulusi seluruh 8 mata kuliah Semester Pertama dengan "
                "nilai rata-rata 12,83, sehingga kelima model memberi probabilitas risiko rendah antara 0,0000 hingga 0,0694 "
                "(`Pred = 0`); baik waktu terjadinya *dropout* maupun faktor pemicunya tidak terekam dalam dataset [27]. Pada kasus "
                "`#535` (mahasiswa *Enrolled* dengan 6 mata kuliah diambil, 0 lulus, nilai 0,00), seluruh model memberi skor risiko "
                "0,9168 hingga 0,9660 (`Pred = 1`); karena mahasiswa masih terdaftar pada batas durasi studi normal dan hasil "
                "akhirnya belum teramati [12], kasus ini tercatat sebagai positif palsu terhadap label biner operasional "
                "(*right-censoring*), bukan bukti pasti kegagalan prediksi jangka panjang. Pada kasus `#117` (ambil 5, lulus 0, nilai "
                "0,00 di Semester Pertama namun berlabel akhir *Graduate*), skor risiko berkisar 0,7273 hingga 0,9674 (`Pred = 1`) "
                "karena perkembangan akademik semester berikutnya sengaja tidak dimasukkan ke fitur awal. Sebaliknya, pada kasus "
                "perbatasan `#38` (ambil 7, lulus 6, nilai 11,67; aktual *Dropout*), estimasi peluang menyebar lebar antarkeluarga "
                "model di sekitar ambang 0,50 (`0,2589` pada *Random Forest*, `0,4173` pada *Gradient Boosting*, `0,4999` pada Regresi "
                "Logistik, `0,5185` pada *Decision Tree*, dan `0,7994` pada *MLP*)."
            ),
        ],
        "TBL5",
    ),
    (
        "3.4. Audit Subkelompok Demografis dan Analisis Sensitivitas Tanpa Enrolled",
        [
            (
                "Untuk mencegah kesimpulan keadilan semu dari metrik agregat [4], [26], prediksi eksploratif-deskriptif "
                "`LogisticRegression (C = 0,3)` pada partisi `n = 885` (ambang evaluasi 0,50) diaudit lintas sebelas segmen demografis "
                "menggunakan selang kepercayaan Wilson 95% [30] pada tabel 6 dan gambar 4. Dua subkelompok berstatus "
                "`INSUFFICIENT_EVIDENCE` akibat `n_positive < 30`, yaitu penerima beasiswa (`n_total = 205`, `n_positive = 19`, "
                "*Recall* 0,3158 `[0,1536; 0,5399]`) serta mahasiswa internasional (`n_total = 24`, `n_positive = 9`, *Recall* 0,4444 "
                "`[0,1888; 0,7333]`), yang membuktikan bahwa ukuran kelompok besar (`n = 205`) tetap menghasilkan rentang "
                "ketidakpastian *Recall* sangat lebar bila kejadian positifnya sedikit. Pada kelompok `SCREENING_OK`, *Recall* dan "
                "*FPR* bervariasi mengikuti interaksi ambang tetap 0,50 dengan perbedaan prevalensi dasar: kelompok usia `<= 20` "
                "tahun (`n = 490`, `pos = 107`) mencatat *Recall* 0,5047 `[0,4114; 0,5976]` dan *FPR* 0,0418 `[0,0259; 0,0668]`, usia "
                "`21–25` tahun mencatat *Recall* 0,6552 `[0,5267; 0,7644]` dan *FPR* 0,0492 `[0,0227; 0,1032]`, sedangkan usia `> 25` "
                "tahun (`n = 215`, `pos = 119`) mencatat *Recall* 0,7395 `[0,6540; 0,8100]` dengan *FPR* 0,1667 `[0,1053; 0,2537]`. "
                "Perbedaan serupa antara mahasiswa laki-laki (*Recall* 0,7103; *FPR* 0,0941; prevalensi 46,03%) dan perempuan "
                "(*Recall* 0,5540; *FPR* 0,0510; prevalensi 24,39%) merupakan variasi deskriptif pada ambang tunggal, bukan bukti "
                "diskriminasi kausal."
            ),
            (
                "Tabel 7 menyajikan analisis sensitivitas eksploratif dengan *Nested Cross-Validation* terisolasi pada subset tanpa "
                "mahasiswa *Enrolled* (*Dropout* lawan *Graduate*, `n_dev = 2.904`, `n_test = 726`). Penghapusan kelas *Enrolled* "
                "mengubah definisi target, mengubah komposisi populasi evaluasi, serta menaikkan prevalensi positif dari 32,12% "
                "menjadi 39,15%, sehingga *Average Precision* `DummyClassifier` ikut naik sebesar +0,0702 poin dari 0,3213 menjadi "
                "0,3915 [23]. Di atas *baseline* baru tersebut, *Mean CV AP* seluruh model bergeser ke rentang 0,8753 hingga 0,9173 "
                "(`GradientBoosting` 0,9173 ± 0,0129, *Test eksploratif AP* 0,9191; `LogisticRegression C = 0,3` 0,9109 ± 0,0128, "
                "*Test eksploratif AP* 0,9183; `RandomForest` 0,9085 ± 0,0131; `MLP` 0,9039 ± 0,0131; `DecisionTree` 0,8753 ± "
                "0,0173). Karena *AP* peka terhadap prevalensi positif dan subset ini bukan kohort validasi eksternal baru, kenaikan "
                "0,09–0,13 poin tersebut mencerminkan gabungan pergeseran prevalensi dasar dan hilangnya ambiguitas kelompok aktif "
                "*Enrolled*, bukan semata-mata peningkatan daya diskriminasi intrinsik model."
            ),
        ],
        ("TBL6", "FIG4", "TBL7"),
    ),
    (
        "3.5. Sintesis Literatur, Keterbatasan Penelitian, dan Implikasi Tata Kelola",
        [
            (
                "Hasil eksperimen ini memperkaya sintesis literatur prediksi dini *dropout* terbaru. Sejalan dengan temuan Berens "
                "*et al.* [5], Kemper *et al.* [6], Fernández-García *et al.* [7], Curbani *et al.* [8], dan Vaarma dan Li [9], "
                "capaian akademik pada akhir Semester Pertama terbukti sudah mengandung sinyal prediktif kuat (*CV ROC-AUC* "
                "sekitar 0,87–0,88; *CV AP* sekitar 0,82) tanpa menyertakan nilai Semester Kedua yang memicu *temporal leakage* [12], [20]. Berbeda "
                "dari studi Villar dan de Andrade [13] pada dataset Portalegre yang meniadakan Regresi Logistik akibat kolinearitas "
                "fitur serta kohort teknik Curbani *et al.* [8] yang menempatkan *Random Forest* di posisi teratas, penambahan "
                "penalti *L2* pada matriks 228 fitur Semester Pertama membuat Regresi Logistik melampaui *Random Forest* (+0,0074 "
                "*CV AP*) dan bersaing sangat rapat dengan *Gradient Boosting* (selisih -0,0008 *CV AP*). Temuan bahwa model "
                "berkompleksitas lebih tinggi tidak otomatis memberi lonjakan kinerja yang konsisten selaras dengan tinjauan Duro "
                "*et al.* [4], evaluasi ansambel Arévalo-Cordovilla dan Peña [16], serta literatur data tabular Shwartz-Ziv dan "
                "Armon [17], Grinsztajn *et al.* [18], dan Borisov *et al.* [19]. Di samping itu, konsentrasi positif palsu pada "
                "mahasiswa *Enrolled* serta lolosnya kasus `#801` memperluas temuan analisis kesalahan Hidayat *et al.* [21] mengenai "
                "*silent dropout* pada mahasiswa yang masih tercatat aktif dan menegaskan batas klasifikasi biner statis di bawah "
                "jendela pengamatan tersensor [27]."
            ),
            (
                "Tujuh keterbatasan metodologis harus dinyatakan secara terbuka: (1) pemakaian ulang partisi uji historis (`n = 885`) "
                "sejak P11–P12 membuat partisi tersebut tidak berlaku sebagai *blind test* murni dan belum tersedia validasi eksternal "
                "lintas institusi [4], [20]; (2) ketiadaan kolom tahun angkatan pada UCI ID 697 (hanya 10 kombinasi indikator "
                "makroekonomi) menghalangi pengujian *temporal holdout* atau *out-of-time validation* sebagaimana diterapkan Curbani "
                "*et al.* [8] dan Hidayat *et al.* [21]; (3) penyensoran kanan kelas *Enrolled* (17,95%) membatasi interpretasi label "
                "negatif terhadap hasil studi jangka panjang [12], [27]; (4) anggaran ruang pencarian pada protokol *Harmonized 5×3 "
                "Nested-CV* tidak seragam (6 hingga 24 kandidat) dan `MLP (no-ES)` belum konvergen pada `max_iter = 300` (125 "
                "peringatan), sedangkan pada `MLP (ES)` utama 10% fraksi validasi internal dipisahkan sesudah penskalaan lipatan latih "
                "luar; (5) rasio waktu komputasi hanya mencerminkan median *single-fit* satu estimator pada `AMD Ryzen 7 7435HS` "
                "(`Python 3.14.5`, `scikit-learn 1.9.1`); (6) ambang 0,50 merupakan ambang evaluasi standar yang belum dikalibrasi "
                "terhadap kapasitas kuota layanan konseling kampus [8]; dan (7) struktur kurikulum serta pendanaan pendidikan tinggi "
                "Portugal membatasi generalisasi langsung ke perguruan tinggi di Indonesia tanpa pelatihan dan kalibrasi ulang lokal."
            ),
            (
                "Implikasi praktis penelitian ini menempatkan model semata-mata sebagai alat bantu identifikasi awal dalam skema "
                "pendampingan akademik berbantuan manusia (*human-in-the-loop*), bukan bukti bahwa sistem operasional kampus telah "
                "diimplementasikan [4], [25]. Mengingat adanya negatif palsu berprestasi awal tinggi (`#801`), positif palsu yang "
                "akhirnya lulus (`#117`), serta lebarnya selang Wilson 95% pada subkelompok kecil seperti penerima beasiswa "
                "(`n_positive = 19`) [26], keluaran skor risiko dilarang keras digunakan untuk keputusan otomatis terkait pemberian "
                "atau pencabutan beasiswa, penjatuhan sanksi akademik, penentuan kelulusan, seleksi penerimaan atau daftar ulang, "
                "maupun pelabelan permanen mahasiswa. Pengembangan selanjutnya direkomendasikan mencakup validasi temporal "
                "antarkohort [8], [21], validasi eksternal pada data perguruan tinggi Indonesia, pemodelan kesintasan atau risiko "
                "bersaing untuk menangani penyensoran kanan *Enrolled* [27], penyesuaian ambang berbasis kapasitas intervensi dosen "
                "wali, serta rancangan pemantauan pergeseran distribusi dan kalibrasi (*drift and calibration monitoring*) apabila "
                "kelak diuji secara prospektif. Sebagai pengungkapan integritas akademik, pemfaktoran kode portabel dan penataan "
                "dokumen dibantu *Antigravity* sedangkan peninjauan kritis metodologi dibantu *ChatGPT*, dengan seluruh eksekusi, "
                "verifikasi bukti, pemeriksaan literatur, dan tanggung jawab ilmiah berada pada penulis."
            ),
        ],
        None,
    ),
]


KESIMPULAN_PARAS = [
    (
        "Perbandingan terkontrol pada 28 fitur akhir Semester Pertama dataset UCI ID 697 (`N = 4.424`) di *Development Set* "
        "(`n = 3.539`) menunjukkan bahwa peningkatan kompleksitas model nonlinier tidak memberikan keunggulan kinerja yang "
        "konsisten atas Regresi Logistik berpenalti *L2*. Pada protokol utama *5-fold Stratified Cross-Validation*, seluruh "
        "model pembelajar melampaui `DummyClassifier` (*Mean CV AP* 0,3213 ± 0,0007): *Gradient Boosting* mencatat rata-rata "
        "*AP* 0,8226 ± 0,0229 dan `LogisticRegression (C = 0,3)` mencatat 0,8219 ± 0,0218 (selisih deskriptif +0,0008 ± 0,0133; "
        "*Gradient Boosting* unggul pada 2 dari 5 lipatan tanpa uji signifikansi inferensial), diikuti *Random Forest* "
        "(0,8145 ± 0,0107, simpangan baku terendah di antara tiga model pohon ber-*Nested-CV*, dibanding *RF* bawaan 0,0085), "
        "*MLP* ber-*early stopping* (0,7939 ± 0,0127), serta pohon tunggal (0,7492 ± 0,0232), sementara protokol *5×3 "
        "Nested-CV* memilih `C = 0,3` pada 4 dari 5 lipatan (0,8216 ± 0,0219). Murni berdasarkan bukti *Development Set* "
        "(tanpa memakai skor partisi uji historis yang secara deskriptif terpisah mencatat *AP* 0,8328 pada `n = 885`), "
        "`LogisticRegression (C = 0,3)` dipertahankan sebagai model acuan karena kompromi *AP*, kedekatan *calibration slope* "
        "0,9817 dan *intercept* -0,0128 (berimbang dengan *Gradient Boosting* pada *Brier* 0,1194 dan *ECE-10* 0,0121), celah "
        "*Train-CV* terkecil di antara model pembelajar (+0,0256), median *fit* tunggal *Dev-only* 22,2 kali lebih cepat "
        "(0,1238 lawan 2,7504 detik), serta keterjelasan *log-odds*."
    ),
    (
        "Analisis kesalahan memperlihatkan bahwa 65,79% hingga 83,33% positif palsu lintas model terkonsentrasi pada mahasiswa "
        "*Enrolled* yang tersensor kanan, sedangkan kenaikan *CV AP* ke 0,8753–0,9173 saat *Enrolled* dikecualikan turut "
        "didorong peningkatan prevalensi positif dari 32,12% ke 39,15% (`Dummy AP` naik +0,0702 ke 0,3915). Mengingat riwayat "
        "pemakaian partisi uji historis, ketiadaan validasi eksternal maupun *temporal holdout*, ketidaksetaraan anggaran "
        "pencarian *Nested-CV*, ketidakpastian subkelompok kecil, dan konteks institusi Portugal, model hanya layak dijadikan "
        "alat bantu identifikasi awal berbantuan manusia (*human-in-the-loop*) serta dilarang untuk keputusan otomatis "
        "beasiswa, sanksi, kelulusan, penerimaan, atau pelabelan mahasiswa. Studi lanjutan perlu menerapkan validasi temporal "
        "dan eksternal pada kohort perguruan tinggi Indonesia, pemodelan kesintasan penyensoran kanan, kalibrasi ambang "
        "berbasis kapasitas konseling, serta pemantauan model prospektif."
    ),
]


REFERENCES_IEEE = [
    "[1]\tE. Alyahyan and D. Düştegör, “Predicting academic success in higher education: literature review and best practices,” *Int. J. Educ. Technol. High. Educ.*, vol. 17, no. 1, art. no. 3, pp. 1–21, 2020, doi: 10.1186/s41239-020-0177-7.",
    "[2]\tA. Behr, M. Giese, H. D. Teguim K., and K. Theune, “Early prediction of university dropouts – A random forest approach,” *Jahrb. Natl. Okon. Stat.*, vol. 240, no. 6, pp. 743–789, 2020, doi: 10.1515/jbnst-2019-0006.",
    "[3]\tD. Bañeres, M. E. Rodríguez, A. E. Guerrero-Roldán, and A. Karadeniz, “An early warning system to detect at-risk students in online higher education,” *Appl. Sci.*, vol. 10, no. 13, art. no. 4427, 2020, doi: 10.3390/app10134427.",
    "[4]\tB. Duro, A. Gomes, F. B. Correia, A. R. Borges, and J. Bernardino, “Machine learning and deep learning for dropout prediction in higher education: A review,” *Computers*, vol. 15, no. 3, art. no. 164, Mar. 2026, doi: 10.3390/computers15030164.",
    "[5]\tJ. Berens, K. Schneider, S. Görtz, S. Oster, and J. Burghoff, “Early detection of students at risk – Predicting student dropouts using administrative student data from German universities and machine learning methods,” *J. Educ. Data Min.*, vol. 11, no. 3, pp. 1–41, 2019, doi: 10.5281/zenodo.3594771.",
    "[6]\tL. Kemper, G. Vorhoff, and B. U. Wigger, “Predicting student dropout: A machine learning approach,” *Eur. J. High. Educ.*, vol. 10, no. 1, pp. 28–47, 2020, doi: 10.1080/21568235.2020.1718520.",
    "[7]\tA. J. Fernández-García, J. C. Preciado, F. J. Melchor, R. Rodríguez-Echeverría, J. M. Conejero, and F. Sánchez-Figueroa, “A real-life machine learning experience for predicting university dropout at different stages using academic data,” *IEEE Access*, vol. 9, pp. 133076–133090, 2021, doi: 10.1109/ACCESS.2021.3115851.",
    "[8]\tF. Curbani, A. Zanella, and A. W. Zibetti, “A machine learning approach to predicting student dropout and supporting timely intervention,” *J. Appl. Res. High. Educ.*, ahead-of-print, pp. 1–18, Apr. 2026, doi: 10.1108/JARHE-07-2025-0538.",
    "[9]\tM. Vaarma and H. Li, “Predicting student dropouts with machine learning: An empirical study in Finnish higher education,” *Technol. Soc.*, vol. 76, art. no. 102474, 2024, doi: 10.1016/j.techsoc.2024.102474.",
    "[10]\tT.-T. Huynh-Cam, L.-S. Chen, and T.-C. Lu, “Early prediction models and crucial factor extraction for first-year undergraduate student dropouts,” *J. Appl. Res. High. Educ.*, vol. 17, no. 2, pp. 624–639, 2024, doi: 10.1108/JARHE-10-2023-0461.",
    "[11]\tM. V. Martins, D. Tolledo, J. Machado, L. M. T. Baptista, and V. Realinho, “Early prediction of student’s performance in higher education: A case study,” in *Trends and Applications in Information Systems and Technologies (WorldCIST 2021)*, Adv. Intell. Syst. Comput., vol. 1365, Cham, Switzerland: Springer, 2021, pp. 166–175, doi: 10.1007/978-3-030-72657-7_16.",
    "[12]\tV. Realinho, J. Machado, L. Baptista, and M. V. Martins, “Predicting student dropout and academic success,” *Data*, vol. 7, no. 11, art. no. 146, 2022, doi: 10.3390/data7110146.",
    "[13]\tA. Villar and C. R. V. de Andrade, “Supervised machine learning algorithms for predicting student dropout and academic success: a comparative study,” *Discov. Artif. Intell.*, vol. 4, no. 1, art. no. 2, Jan. 2024, doi: 10.1007/s44163-023-00079-z.",
    "[14]\tL. Breiman, “Random forests,” *Mach. Learn.*, vol. 45, no. 1, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.",
    "[15]\tJ. H. Friedman, “Greedy function approximation: A gradient boosting machine,” *Ann. Stat.*, vol. 29, no. 5, pp. 1189–1232, 2001, doi: 10.1214/aos/1013203451.",
    "[16]\tF. E. Arévalo-Cordovilla and M. Peña, “Evaluating ensemble models for fair and interpretable prediction in higher education using multimodal data,” *Sci. Rep.*, vol. 15, no. 1, art. no. 29420, Aug. 2025, doi: 10.1038/s41598-025-15388-9.",
    "[17]\tR. Shwartz-Ziv and A. Armon, “Tabular data: Deep learning is not all you need,” *Inf. Fusion*, vol. 81, pp. 84–90, 2022, doi: 10.1016/j.inffus.2021.11.011.",
    "[18]\tL. Grinsztajn, E. Oyallon, and G. Varoquaux, “Why do tree-based models still outperform deep learning on typical tabular data?,” in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 35, 2022, pp. 507–520, doi: 10.52202/068431-0037.",
    "[19]\tV. Borisov, T. Leemann, K. Seßler, J. Haug, M. Pawelczyk, and G. Kasneci, “Deep neural networks and tabular data: A survey,” *IEEE Trans. Neural Netw. Learn. Syst.*, vol. 35, no. 6, pp. 7499–7519, 2024, doi: 10.1109/TNNLS.2022.3229161.",
    "[20]\tS. Kapoor and A. Narayanan, “Leakage and the reproducibility crisis in machine-learning-based science,” *Patterns*, vol. 4, no. 9, art. no. 100804, 2023, doi: 10.1016/j.patter.2023.100804.",
    "[21]\tN. Hidayat, L. Afuan, and H. R. Jannah, “Prescriptive learning analytics for student dropout: Integrating temporal velocity and counterfactual explanations in longitudinal data,” *J. Comput. Theor. Appl.*, vol. 3, no. 4, pp. 627–646, May 2026, doi: 10.62411/jcta.15920.",
    "[22]\tA. Vabalas, E. Gowen, E. Poliakoff, and A. J. Casson, “Machine learning algorithm validation with a limited sample size,” *PLOS ONE*, vol. 14, no. 11, art. no. e0224365, 2019, doi: 10.1371/journal.pone.0224365.",
    "[23]\tT. Saito and M. Rehmsmeier, “The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets,” *PLOS ONE*, vol. 10, no. 3, art. no. e0118432, 2015, doi: 10.1371/journal.pone.0118432.",
    "[24]\tT. Silva Filho, H. Song, M. Perello-Nieto, R. Santos-Rodríguez, M. Kull, and P. Flach, “Classifier calibration: A survey on how to assess and improve predicted class probabilities,” *Mach. Learn.*, vol. 112, no. 9, pp. 3211–3260, 2023, doi: 10.1007/s10994-023-06336-7.",
    "[25]\tH. Khosravi *et al.*, “Explainable artificial intelligence in education,” *Comput. Educ.: Artif. Intell.*, vol. 3, art. no. 100074, 2022, doi: 10.1016/j.caeai.2022.100074.",
    "[26]\tR. S. Baker and A. Hawn, “Algorithmic bias in education,” *Int. J. Artif. Intell. Educ.*, vol. 32, no. 4, pp. 1052–1092, 2022, doi: 10.1007/s40593-021-00285-9.",
    "[27]\tD. A. Gutierrez-Pachas, G. Garcia-Zanabria, E. Cuadros-Vargas, G. Camara-Chavez, and E. Gomez-Nieto, “Supporting decision-making process on higher education dropout by analyzing academic, socioeconomic, and equity factors through machine learning and survival analysis methods in the Latin American context,” *Educ. Sci.*, vol. 13, no. 2, art. no. 154, Feb. 2023, doi: 10.3390/educsci13020154.",
    "[28]\tV. Realinho, M. Vieira Martins, J. Machado, and L. Baptista, “Predict Students’ Dropout and Academic Success,” UCI Machine Learning Repository, Dataset ID 697, 2021, doi: 10.24432/C5MC89.",
    "[29]\tF. Pedregosa *et al.*, “Scikit-learn: Machine learning in Python,” *J. Mach. Learn. Res.*, vol. 12, pp. 2825–2830, 2011. [Online]. Available: https://jmlr.org/papers/v12/pedregosa11a.html",
    "[30]\tL. D. Brown, T. T. Cai, and A. DasGupta, “Interval estimation for a binomial proportion,” *Stat. Sci.*, vol. 16, no. 2, pp. 101–133, 2001, doi: 10.1214/ss/1009213286.",
]


# =============================================================================
# 2. TABLES & FIGURES SPECIFICATION (KONSTELASI 3-LINE HORIZONTAL BOOKTABS)
# =============================================================================

TABLES_SPEC = {
    "TBL1": {
        "num": "Tabel 1.",
        "caption": "Audit waktu ketersediaan seluruh 37 kolom dataset UCI ID 697 dan skema prapemrosesan pada titik prediksi akhir Semester Pertama.",
        "headers": ["Kelompok Variabel", "Jml", "Rincian Kolom Utama", "Status", "Perlakuan dalam Pipeline / Alasan"],
        "widths_mm": [33, 10, 56, 18, 42],
        "aligns": ["left", "center", "left", "center", "left"],
        "rows": [
            ["Numerik pendaftaran & makroekonomi", "7", "Age at enrollment, Admission grade, Previous qualification (grade), Application order, Unemployment rate, Inflation rate, GDP", "Dipakai", "SimpleImputer(median) + StandardScaler (7 kolom)"],
            ["Numerik akademik Semester 1", "6", "Curricular units 1st sem (credited, enrolled, evaluations, approved, grade, without evaluations)", "Dipakai", "SimpleImputer(median) + StandardScaler (6 kolom)"],
            ["Biner pendaftaran {0, 1}", "6", "Gender, Daytime/evening attendance, Displaced, Educational special needs, Scholarship holder, International", "Dipakai", "SimpleImputer(most_frequent), skala asli {0, 1} (6 kolom)"],
            ["Kategorikal nominal tak berurutan", "9", "Marital status, Application mode, Course, Previous qualification, Nacionality, Mother's/Father's qualification & occupation", "Dipakai", "SimpleImputer(most_frequent) + OneHotEncoder(ignore) (209 kolom Dev)"],
            ["Akademik Semester 2", "6", "Curricular units 2nd sem (credited, enrolled, evaluations, approved, grade, without evaluations)", "Dikeluarkan", "Mencegah temporal leakage (belum tersedia di akhir Sem. 1)"],
            ["Administratif pembayaran", "2", "Debtor, Tuition fees up to date", "Dikeluarkan", "Eksklusi konservatif (periode pembaruan status tidak bertanggal)"],
            ["Target status studi", "1", "Target (Graduate = 2.209; Dropout = 1.421; Enrolled = 794)", "Target", "Dipetakan biner: Dropout = 1 (32,12%), lainnya = 0 (67,88%)"],
        ],
        "footnote": "a Total 28 fitur terpilih menghasilkan 228 kolom matriks fitur pada Development Set (n = 3.539) di dalam ColumnTransformer.",
    },
    "TBL2": {
        "num": "Tabel 2.",
        "caption": "Perbandingan kinerja 10 konfigurasi model pada 5-fold Stratified Cross-Validation di Development Set (n = 3.539; ambang klasifikasi 0,50).",
        "headers": ["Konfigurasi Model", "Train AP", "Mean CV AP ± SD", "Gap AP", "Mean ROC-AUC ± SD", "Precision", "Recall", "F1 ± SD", "Brier ± SD"],
        "widths_mm": [34, 12, 23, 12, 23, 13, 10, 16, 16],
        "aligns": ["left", "right", "right", "right", "right", "right", "right", "right", "right"],
        "rows": [
            ["DummyClassifier (prior)", "0,3213", "0,3213 ± 0,0007", "0,0000", "0,5000 ± 0,0000", "0,0000", "0,0000", "0,0000 ± 0,0000", "0,2181 ± 0,0003"],
            ["LogisticRegression (C = 1,0)", "0,8535", "0,8220 ± 0,0233", "+0,0315", "0,8782 ± 0,0169", "0,7930", "0,6420", "0,7092 ± 0,0156", "0,1205 ± 0,0085"],
            ["LogisticRegression (C = 0,3)a", "0,8475", "0,8219 ± 0,0218", "+0,0256", "0,8792 ± 0,0156", "0,8072", "0,6402", "0,7137 ± 0,0191", "0,1198 ± 0,0069"],
            ["DecisionTree (bawaan)", "1,0000", "0,5164 ± 0,0213", "+0,4836", "0,7252 ± 0,0196", "0,6377", "0,6165", "0,6261 ± 0,0283", "0,2359 ± 0,0128"],
            ["DecisionTree (Nested-CV)", "0,8295", "0,7492 ± 0,0232", "+0,0803", "0,8334 ± 0,0202", "0,7496", "0,6262", "0,6819 ± 0,0150", "0,1414 ± 0,0082"],
            ["RandomForest (bawaan, n = 200)", "1,0000", "0,8075 ± 0,0085", "+0,1925", "0,8692 ± 0,0079", "0,8294", "0,5840", "0,6851 ± 0,0096", "0,1279 ± 0,0020"],
            ["RandomForest (Nested-CV)", "0,9549", "0,8145 ± 0,0107", "+0,1404", "0,8726 ± 0,0133", "0,8141", "0,6139", "0,6997 ± 0,0147", "0,1237 ± 0,0036"],
            ["GradientBoosting (bawaan)", "0,8880", "0,8200 ± 0,0229", "+0,0680", "0,8769 ± 0,0177", "0,8097", "0,6526", "0,7225 ± 0,0249", "0,1198 ± 0,0077"],
            ["GradientBoosting (Nested-CV)", "0,8782", "0,8226 ± 0,0229", "+0,0555", "0,8793 ± 0,0178", "0,8116", "0,6455", "0,7184 ± 0,0294", "0,1194 ± 0,0077"],
            ["MLPClassifier ((32,) ReLU, ES)", "0,8348", "0,7939 ± 0,0127", "+0,0409", "0,8632 ± 0,0130", "0,7988", "0,5787", "0,6706 ± 0,0102", "0,1303 ± 0,0045"],
        ],
        "footnote": "a Model acuan terpilih murni dari bukti Development Set (Mean CV AP, slope/intercept kalibrasi & Brier, celah Train-CV terendah di antara model pembelajar prediktif, efisiensi single-fit, dan keterjelasan log-odds; skor partisi uji historis tidak dipakai untuk seleksi). Simpangan baku dihitung antar-5 lipatan (ddof = 1).",
    },
    "TBL3": {
        "num": "Tabel 3.",
        "caption": "Selisih berpasangan per lipatan terhadap LogisticRegression (C = 0,3) dan benchmark waktu Dev-only (5 pengulangan, n_fit = 2.831, n_pred = 708).",
        "headers": ["Perwakilan Model", "Selisih Mean CV AP ± SD", "Rentang Selisih Lipatan", "Lipatan Unggul / Kalah", "Median Fit Tunggal (dtk)", "Median Prediksi (dtk)"],
        "widths_mm": [41, 29, 28, 22, 20, 19],
        "aligns": ["left", "right", "center", "center", "right", "right"],
        "rows": [],
        "footnote": "a Pengukuran single-fit (n_jobs = 1) diisolasi murni pada sub-split 80/20 di Development Set (n_fit = 2.831, n_pred = 708, nol akses Test Set) menggunakan AMD Ryzen 7 7435HS (Python 3.14.5, scikit-learn 1.9.1).",
    },
    "TBL4": {
        "num": "Tabel 4.",
        "caption": "Perbandingan deskriptif pada partisi uji historis (n = 885; 284 Dropout; ambang 0,50) lintas keluarga model beserta asal positif palsu.",
        "headers": ["Model (Fit pada Dev)", "Test AP", "ROC-AUC", "Precision", "Recall", "Specificity", "F1", "Brier", "TP / FP / TN / FN", "FP Enrolled"],
        "widths_mm": [34, 11, 13, 13, 11, 15, 11, 11, 24, 16],
        "aligns": ["left", "right", "right", "right", "right", "right", "right", "right", "center", "center"],
        "rows": [],
        "footnote": "a Partisi n = 885 memiliki riwayat evaluasi pada P11-P12 sehingga bersifat perbandingan deskriptif historis dan bukan blind test baru. Kolom FP Enrolled menunjukkan proporsi positif palsu yang berstatus asli Enrolled.",
    },
    "TBL5": {
        "num": "Tabel 5.",
        "caption": "Perbandingan probabilitas prediksi P(Dropout) lintas lima keluarga model pada empat kasus kesalahan representatif di Test Set.",
        "headers": ["Indeks & Profil Kasus (Sem. 1)", "Status Asli (Label)", "LogReg (C=0,3)", "Decision Tree", "Random Forest", "Gradient Boosting", "MLP ((32,))", "Diagnosis Sumber Masalah"],
        "widths_mm": [35, 20, 14, 14, 14, 15, 14, 33],
        "aligns": ["left", "center", "right", "right", "right", "right", "right", "left"],
        "rows": [
            ["#801: Ambil 8, Lulus 8, Nilai 12,83", "Dropout (1)", "0,0232 (0)", "0,0000 (0)", "0,0694 (0)", "0,0588 (0)", "0,0298 (0)", "FN serempak: tercatat Dropout di akhir pengamatan meski capaian Sem. 1 tinggi; waktu & penyebab tak teramati"],
            ["#535: Ambil 6, Lulus 0, Nilai 0,00", "Enrolled (0)", "0,9495 (1)", "0,9500 (1)", "0,9642 (1)", "0,9168 (1)", "0,9660 (1)", "FP target operasional (*right-censoring*): aktif, lulus 0 Sem. 1"],
            ["#117: Ambil 5, Lulus 0, Nilai 0,00", "Graduate (0)", "0,9403 (1)", "0,7273 (1)", "0,8491 (1)", "0,8038 (1)", "0,9674 (1)", "FP serempak: lulus 0 Sem. 1 namun tercatat Graduate; data lanjutan tidak teramati"],
            ["#38: Ambil 7, Lulus 6, Nilai 11,67", "Dropout (1)", "0,4999 (0)", "0,5185 (1)", "0,2589 (0)", "0,4173 (0)", "0,7994 (1)", "Kasus perbatasan: sensitivitas ambang potong biner di sekitar 0,50"],
        ],
        "footnote": "a Angka di dalam tanda kurung setelah probabilitas menyatakan keputusan prediksi biner (0 atau 1) pada ambang tetap 0,50.",
    },
    "TBL6": {
        "num": "Tabel 6.",
        "caption": "Audit performa subkelompok LogisticRegression (C = 0,3) pada partisi uji historis (n = 885; ambang 0,50) beserta selang kepercayaan Wilson 95%.",
        "headers": ["Subkelompok", "n (Pos / Neg)", "TP / FP / TN / FN", "Recall [Wilson 95% CI]", "FPR [Wilson 95% CI]", "F1", "Status Bukti"],
        "widths_mm": [27, 20, 22, 26, 26, 11, 27],
        "aligns": ["left", "center", "center", "center", "center", "right", "center"],
        "rows": [],
        "footnote": "a INSUFFICIENT = INSUFFICIENT_EVIDENCE karena n_total < 50 atau n_positive < 30; SCREENING_OK menyatakan batas penyaringan operasional proyek dan bukan jaminan presisi statistik mutlak.",
    },
    "TBL7": {
        "num": "Tabel 7.",
        "caption": "Hasil analisis sensitivitas eksploratif Nested Cross-Validation tanpa kelas Enrolled (Dropout lawan Graduate; n_dev = 2.904, n_test = 726).",
        "headers": ["Konfigurasi Model (Tanpa Enrolled)", "Mean Train AP", "Mean CV AP ± SD", "Mean CV ROC-AUC ± SD", "Mean CV F1", "Mean CV Brier", "Test AP Eksploratif"],
        "widths_mm": [43, 16, 24, 25, 15, 16, 20],
        "aligns": ["left", "right", "right", "right", "right", "right", "right"],
        "rows": [],
        "footnote": "a Seluruh pemilihan hyperparameter pohon dilakukan ulang dengan Nested CV murni pada subset Development tanpa Enrolled (n = 2.904). Evaluasi ini bersifat eksploratif terhadap perubahan populasi target dan bukan blind test baru.",
    },
}


def refresh_tables_from_csv() -> None:
    """Memuat baris Tabel 2, 3, 4, 6, dan 7 langsung dari CSV terverifikasi agar nol deviasi transkripsi."""
    # TBL2 from tabel01
    t1 = pd.read_csv(TABLES_DIR / "tabel01_perbandingan_5fold_cv_10_model.csv")
    lbl2 = {
        "DummyClassifier (prior)": "DummyClassifier (prior)",
        "LogisticRegression (C=1.0, default)": "LogisticRegression (C = 1,0)",
        "LogisticRegression (C=0.3, P12)": "LogisticRegression (C = 0,3)a",
        "DecisionTree (default)": "DecisionTree (bawaan)",
        "DecisionTree (tuned Nested-CV)": "DecisionTree (Nested-CV)",
        "RandomForest (default, n=200)": "RandomForest (bawaan, n = 200)",
        "RandomForest (tuned Nested-CV)": "RandomForest (Nested-CV)",
        "GradientBoosting (default)": "GradientBoosting (bawaan)",
        "GradientBoosting (tuned Nested-CV)": "GradientBoosting (Nested-CV)",
        "MLPClassifier ((32,) ReLU, ES)": "MLPClassifier ((32,) ReLU, ES)",
    }
    TABLES_SPEC["TBL2"]["rows"] = [
        [
            lbl2[r["model"]],
            fmt_id(r["mean_train_ap"]),
            f"{fmt_id(r['mean_cv_ap'])} ± {fmt_id(r['sd_cv_ap'])}",
            "0,0000" if abs(r["gap_train_cv_ap"]) < 1e-6 else fmt_id(r["gap_train_cv_ap"], signed=True),
            f"{fmt_id(r['mean_cv_roc_auc'])} ± {fmt_id(r['sd_cv_roc_auc'])}",
            fmt_id(r["mean_cv_precision"]),
            fmt_id(r["mean_cv_recall"]),
            f"{fmt_id(r['mean_cv_f1'])} ± {fmt_id(r['sd_cv_f1'])}",
            f"{fmt_id(r['mean_cv_brier'])} ± {fmt_id(r['sd_cv_brier'])}",
        ]
        for _, r in t1.iterrows()
    ]

    # TBL3 from tabel02 + tabel03 (Dev-only timing!)
    t2 = pd.read_csv(TABLES_DIR / "tabel02_selisih_berpasangan_per_fold_vs_logreg.csv").set_index("model")
    t3 = pd.read_csv(TABLES_DIR / "tabel03_benchmark_waktu_komputasi_berulang.csv").set_index("model")
    map_t3 = [
        ("LogisticRegression (C=0.3, P12)", "LogisticRegression (C=0.3, P12)", "LogisticRegression (C = 0,3) [Acuan]", True),
        ("LogisticRegression (C=1.0, default)", "LogisticRegression (C=1.0, default)", "LogisticRegression (C = 1,0)", False),
        ("DecisionTree (tuned Nested-CV)", "DecisionTree (tuned, refit single-fit)", "DecisionTree (Nested-CV / refit)", False),
        ("RandomForest (tuned Nested-CV)", "RandomForest (tuned, refit single-fit)", "RandomForest (Nested-CV / refit)", False),
        ("GradientBoosting (tuned Nested-CV)", "GradientBoosting (tuned, refit single-fit)", "GradientBoosting (Nested-CV / refit)", False),
        ("MLPClassifier ((32,) ReLU, ES)", "MLPClassifier ((32,) ReLU, ES)", "MLPClassifier ((32,) ReLU, ES)", False),
    ]
    tbl3_rows = []
    for k2, k3, disp, is_ref in map_t3:
        r2 = t2.loc[k2]
        r3 = t3.loc[k3]
        diff_str = "0,0000 ± 0,0000" if is_ref else f"{fmt_id(r2['mean_diff_vs_logreg_c03'], signed=True)} ± {fmt_id(r2['sd_diff_vs_logreg_c03'])}"
        rng_str = "[0,0000; 0,0000]" if is_ref else f"[{fmt_id(r2['min_fold_diff'], signed=True)}; {fmt_id(r2['max_fold_diff'], signed=True)}]"
        wl_str = "—" if is_ref else f"{int(r2['folds_higher_than_logreg_c03'])} / {int(r2['folds_lower_than_logreg_c03'])}"
        tbl3_rows.append([disp, diff_str, rng_str, wl_str, fmt_id(r3["fit_median_sec"]), fmt_id(r3["predict_median_sec"])])
    TABLES_SPEC["TBL3"]["rows"] = tbl3_rows

    # TBL4 from tabel04
    t4 = pd.read_csv(TABLES_DIR / "tabel04_evaluasi_test_set_lintas_keluarga.csv")
    lbl4 = {
        "DummyClassifier (prior)": "DummyClassifier (prior)",
        "LogisticRegression (C=0.3, P12)": "LogisticRegression (C = 0,3)a",
        "DecisionTree (tuned, refit Dev)": "DecisionTree (tuned, refit Dev)",
        "RandomForest (tuned, refit Dev)": "RandomForest (tuned, refit Dev)",
        "GradientBoosting (tuned, refit Dev)": "GradientBoosting (tuned, refit Dev)",
        "MLPClassifier ((32,) ReLU, ES)": "MLPClassifier ((32,) ReLU, ES)",
    }
    TABLES_SPEC["TBL4"]["rows"] = [
        [
            lbl4[r["model"]],
            fmt_id(r["ap"]),
            fmt_id(r["roc_auc"]),
            fmt_id(r["precision"]),
            fmt_id(r["recall"]),
            fmt_id(r["specificity"]),
            fmt_id(r["f1"]),
            fmt_id(r["brier"]),
            f"{int(r['tp'])} / {int(r['fp'])} / {int(r['tn'])} / {int(r['fn'])}",
            "0 / 0" if int(r["fp"]) == 0 else f"{int(r['fp_from_enrolled'])} / {int(r['fp'])} ({fmt_id(r['fp_from_enrolled']/r['fp']*100, 1)}%)",
        ]
        for _, r in t4.iterrows()
    ]

    # TBL6 from tabel06 (fixing all Gender/Age/Displaced values directly!)
    t6 = pd.read_csv(TABLES_DIR / "tabel06_audit_subkelompok_wilson_95ci.csv")
    sub_order = [
        ("Gender", "0 (Perempuan)", "Gender: Perempuan"),
        ("Gender", "1 (Laki-laki)", "Gender: Laki-laki"),
        ("Scholarship holder", "0 (Tidak)", "Beasiswa: Tidak (0)"),
        ("Scholarship holder", "1 (Ya)", "Beasiswa: Ya (1)"),
        ("Kelompok Usia", "<=20 tahun", "Usia: <= 20 tahun"),
        ("Kelompok Usia", "21-25 tahun", "Usia: 21–25 tahun"),
        ("Kelompok Usia", ">25 tahun", "Usia: > 25 tahun"),
        ("Displaced", "0 (Tidak)", "Pindahan: Tidak (0)"),
        ("Displaced", "1 (Ya)", "Pindahan: Ya (1)"),
        ("Internasional", "0 (Tidak)", "Internasional: Tidak (0)"),
        ("Internasional", "1 (Ya)", "Internasional: Ya (1)"),
        ("Status Asli Target (Audit Enrolled/Right-Censoring)", "Graduate", "Kelas Asli: Graduate"),
        ("Status Asli Target (Audit Enrolled/Right-Censoring)", "Enrolled", "Kelas Asli: Enrolled"),
    ]
    tbl6_rows = []
    for gname, gval, disp in sub_order:
        r = t6[(t6["subgroup_name"] == gname) & (t6["subgroup_value"] == gval)].iloc[0]
        rec_str = "NA (kelas negatif)" if pd.isna(r["recall"]) else f"{fmt_id(r['recall'])} [{fmt_id(r['recall_ci_lower'])}; {fmt_id(r['recall_ci_upper'])}]"
        fpr_str = f"{fmt_id(r['fpr'])} [{fmt_id(r['fpr_ci_lower'])}; {fmt_id(r['fpr_ci_upper'])}]"
        f1_str = "NA" if pd.isna(r["f1"]) else fmt_id(r["f1"])
        st = str(r["evidence_status"])
        st_disp = "INSUFFICIENTa" if st == "INSUFFICIENT_EVIDENCE" else ("SINGLE_CLASS" if st == "SINGLE_CLASS_AUDIT" else st)
        tbl6_rows.append([
            disp,
            f"{int(r['n_total'])} ({int(r['n_positive'])} / {int(r['n_negative'])})",
            f"{int(r['TP'])} / {int(r['FP'])} / {int(r['TN'])} / {int(r['FN'])}",
            rec_str,
            fpr_str,
            f1_str,
            st_disp,
        ])
    TABLES_SPEC["TBL6"]["rows"] = tbl6_rows

    # TBL7 from tabel07
    t7 = pd.read_csv(TABLES_DIR / "tabel07_sensitivitas_eksploratif_tanpa_enrolled.csv")
    lbl7 = {
        "DummyClassifier (prior)": "DummyClassifier (prior)",
        "LogisticRegression (C=0.3, P12)": "LogisticRegression (C = 0,3)",
        "DecisionTree (tuned Nested-CV)": "DecisionTree (tuned Nested-CV)",
        "RandomForest (tuned Nested-CV)": "RandomForest (tuned Nested-CV)",
        "GradientBoosting (tuned Nested-CV)": "GradientBoosting (tuned Nested-CV)",
        "MLPClassifier ((32,) ReLU, ES)": "MLPClassifier ((32,) ReLU, ES)",
    }
    t7["ord"] = t7["model"].apply(lambda m: list(lbl7.keys()).index(m))
    t7 = t7.sort_values("ord")
    TABLES_SPEC["TBL7"]["rows"] = [
        [
            lbl7[r["model"]],
            fmt_id(r["mean_train_ap"]),
            f"{fmt_id(r['mean_cv_ap'])} ± {fmt_id(r['sd_cv_ap'])}",
            f"{fmt_id(r['mean_cv_roc_auc'])} ± {fmt_id(r['sd_cv_roc_auc'])}",
            fmt_id(r["mean_cv_f1"]),
            fmt_id(r["mean_cv_brier"]),
            fmt_id(r["test_ap_eksploratif"]),
        ]
        for _, r in t7.iterrows()
    ]


FIGURES_SPEC = {
    "FIG1": {
        "file": "fig01_distribusi_target_dan_fitur_s1.png",
        "num": "Gambar 1.",
        "caption": "Profil dataset UCI ID 697 (N = 4.424): (a) distribusi tiga kelas asli dan pemetaan target biner; (b) sebaran jumlah mata kuliah lulus Semester Pertama per kelas asli (*Enrolled masih aktif saat penutupan data).",
        "width_mm": 132,
    },
    "FIG2": {
        "file": "fig02_perbandingan_cv_10_model.png",
        "num": "Gambar 2.",
        "caption": "Perbandingan validasi silang lima lipatan pada Development Set (n = 3.539): (a) Mean CV Average Precision (±1 SD) terhadap Mean Train AP; (b) Mean CV Brier Score terhadap median waktu fit tunggal Dev-only (*model utama terpilih).",
        "width_mm": 138,
    },
    "FIG3": {
        "file": "fig03_evaluasi_test_lintas_keluarga.png",
        "num": "Gambar 3.",
        "caption": "Perbandingan deskriptif pada partisi uji historis (n = 885): (a) kurva Precision-Recall lintas keluarga model; (b) kurva ROC lintas keluarga model; (c) matriks kebingungan LogisticRegression (C = 0,3) pada ambang 0,50.",
        "width_mm": 138,
    },
    "FIG4": {
        "file": "fig04_audit_subkelompok_wilson_ci.png",
        "num": "Gambar 4.",
        "caption": "Profil audit subkelompok demografis LogisticRegression (C = 0,3) pada partisi uji historis (n = 885; ambang 0,50) beserta selang kepercayaan Wilson 95%: (a) Recall; (b) False Positive Rate (* = INSUFFICIENT_EVIDENCE).",
        "width_mm": 136,
    },
    "FIG5": {
        "file": "fig05_kalibrasi_oof_dan_koefisien_logreg.png",
        "num": "Gambar 5.",
        "caption": "Evaluasi probabilitas dan keterjelasan pada Development Set (n = 3.539): (a) diagram reliabilitas out-of-fold 10-bin beserta ECE-10; (b) sepuluh prediktor numerik/biner teratas LogisticRegression (C = 0,3) secara asosiatif non-kausal.",
        "width_mm": 138,
    },
}


EQUATIONS_SPEC = {
    "EQ1": ("*AP* = \u2211 (*R*~*k*~ \u2212 *R*~*k*\u22121~) *P*~*k*~", "(1)", "AP = \\sum_{k} (R_k - R_{k-1}) P_k"),
    "EQ2": ("*BS* = (1 / *N*) \u2211 (*p*~*i*~ \u2212 *y*~*i*~)\u00b2", "(2)", "BS = \\frac{1}{N} \\sum_{i=1}^{N} (p_i - y_i)^2"),
    "EQ3": (
        "*CI*~95%~ = [ (*p\u0302* + *z*\u00b2 / 2*m*) \u00b1 *z* \u221a(*p\u0302*(1 \u2212 *p\u0302*)/*m* + *z*\u00b2 / 4*m*\u00b2) ] / (1 + *z*\u00b2 / *m*)",
        "(3)",
        "CI_{95\\%} = \\frac{\\hat{p} + \\frac{z^2}{2m} \\pm z\\sqrt{\\frac{\\hat{p}(1-\\hat{p})}{m} + \\frac{z^2}{4m^2}}}{1 + \\frac{z^2}{m}}",
    ),
}


# =============================================================================
# 3. ANTI-AI & KONSTELASI PROGRAMMATIC QUALITY GATES
# =============================================================================

def verify_text_constraints() -> None:
    def strip_md(s: str) -> str:
        return s.replace("*", "").replace("`", "")

    wc_id = len(strip_md(ABSTRAK_ID).split())
    wc_en = len(strip_md(ABSTRACT_EN).split())
    kw_id = [k.strip() for k in KATA_KUNCI_ID.split(";") if k.strip()]
    kw_en = [k.strip() for k in KEYWORDS_EN.split(";") if k.strip()]

    print(f"Abstrak ID word count : {wc_id} words (limit <= 200) | keywords: {len(kw_id)} (limit <= 5)")
    print(f"Abstract EN word count: {wc_en} words (limit <= 200) | keywords: {len(kw_en)} (limit <= 5)")

    assert wc_id <= 200, f"Abstrak ID exceeds 200 words: {wc_id}"
    assert wc_en <= 200, f"Abstract EN exceeds 200 words: {wc_en}"
    assert len(kw_id) <= 5, f"Kata kunci exceeds 5: {kw_id}"
    assert len(kw_en) <= 5, f"Keywords exceeds 5: {kw_en}"
    assert "[" not in ABSTRAK_ID and "[" not in ABSTRACT_EN, "Abstracts must not contain citations!"

    # Gather all body prose
    all_prose_chunks = [ABSTRAK_ID, ABSTRACT_EN, *PENDAHULUAN_PARAS, *KESIMPULAN_PARAS]
    for _, plist, _ in METODE_SECTIONS + HASIL_SECTIONS:
        for p in plist:
            if p not in EQUATIONS_SPEC:
                all_prose_chunks.append(p)
    full_prose = "\n".join(all_prose_chunks)

    # Anti-AI & KONSTELASI checks
    assert "—" not in full_prose, "Em-dash found in manuscript prose!"
    banned_phrases = [
        "di era digital",
        "seiring perkembangan zaman",
        "tidak dapat dipungkiri",
        "melakukan pengujian terhadap",
        "melakukan analisis terhadap",
        "memainkan peran",
        "bukan sekadar",
        "sangat signifikan",
        "terobosan besar",
        "revolusioner",
        "yang mana",
        "mengungkap mengapa peningkatan kapasitas nonlinier",
        "pola yang persis sama",
    ]
    lower_prose = full_prose.lower()
    for bp in banned_phrases:
        assert bp not in lower_prose, f"Banned cliché/calque phrase found: {bp!r}"

    # Verify IEEE citations [1]..[30] appear in strict ascending order of first appearance!
    body_only = "\n".join([*PENDAHULUAN_PARAS, *(p for _, pl, _ in METODE_SECTIONS + HASIL_SECTIONS for p in pl if p not in EQUATIONS_SPEC), *KESIMPULAN_PARAS])
    seen_order = []
    for m in re.finditer(r"\[(\d+)\]", body_only):
        num = int(m.group(1))
        if num not in seen_order:
            seen_order.append(num)
    expected_order = list(range(1, len(REFERENCES_IEEE) + 1))
    assert seen_order == expected_order, f"Citation first-appearance order mismatch!\nExpected: {expected_order}\nActual  : {seen_order}"
    print(f"Citation order check  : PASS (strict [1]..[{len(REFERENCES_IEEE)}] ascending order, 0 missing, 0 orphan)")


# =============================================================================
# 4. MARKDOWN RENDERER
# =============================================================================

def build_markdown() -> None:
    lines = [
        f"# {TITLE}",
        "",
        f"**{AUTHOR_LINE_KONSTELASI}\\*1**  ",
        f"1{AFFILIATION_TEXT}  ",
        f"E-mail: {EMAIL_TEXT}\\*1",
        "",
        f"**Abstrak.** {ABSTRAK_ID}",
        "",
        f"**Kata kunci:** {KATA_KUNCI_ID}",
        "",
        f"***Abstract.*** *{ABSTRACT_EN.replace('*', '')}*",
        "",
        f"***Keywords:*** *{KEYWORDS_EN}*",
        "",
        "## 1. Pendahuluan",
        "",
    ]
    for p in PENDAHULUAN_PARAS:
        lines.append(p.replace("`", ""))
        lines.append("")

    def append_artifact_md(key: str) -> None:
        if key in FIGURES_SPEC:
            fs = FIGURES_SPEC[key]
            lines.append(f"![{fs['num']} {fs['caption']}](../figures/{fs['file']})")
            lines.append("")
            lines.append(f"**{fs['num']}** {fs['caption']}")
            lines.append("")
        elif key in TABLES_SPEC:
            ts = TABLES_SPEC[key]
            lines.append(f"**{ts['num']}** {ts['caption']}")
            lines.append("")
            lines.append("| " + " | ".join(ts["headers"]) + " |")
            lines.append("| " + " | ".join("---" for _ in ts["headers"]) + " |")
            for r in ts["rows"]:
                lines.append("| " + " | ".join(r) + " |")
            if ts.get("footnote"):
                lines.append("")
                lines.append(f"*{ts['footnote']}*")
            lines.append("")

    lines.append("## 2. Metode")
    lines.append("")
    for sub_title, plist, art in METODE_SECTIONS:
        lines.append(f"### *{sub_title}*")
        lines.append("")
        for p in plist:
            if p in EQUATIONS_SPEC:
                _, eq_num, eq_tex = EQUATIONS_SPEC[p]
                lines.append(f"$${eq_tex} \\qquad {eq_num}$$")
                lines.append("")
            else:
                lines.append(re.sub(r"~([^~]+)~", r"<sub>\1</sub>", p.replace("`", "")))
                lines.append("")
        if art:
            arts = (art,) if isinstance(art, str) else art
            for ak in arts:
                append_artifact_md(ak)

    lines.append("## 3. Hasil dan Pembahasan")
    lines.append("")
    for sub_title, plist, art in HASIL_SECTIONS:
        lines.append(f"### *{sub_title}*")
        lines.append("")
        for p in plist:
            lines.append(p.replace("`", ""))
            lines.append("")
        if art:
            arts = (art,) if isinstance(art, str) else art
            for ak in arts:
                append_artifact_md(ak)

    lines.append("## 4. Kesimpulan")
    lines.append("")
    for p in KESIMPULAN_PARAS:
        lines.append(p.replace("`", ""))
        lines.append("")

    lines.append("## Referensi")
    lines.append("")
    for ref in REFERENCES_IEEE:
        lines.append(ref.replace("\t", " "))
        lines.append("")

    MD_OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Built Markdown manuscript: {MD_OUT}")


# =============================================================================
# 5. WORD (.DOCX) TYPESETTER BUILT DIRECTLY ON COPY OF UAS/Template.docx
# =============================================================================

def add_formatted_runs(
    p: docx.text.paragraph.Paragraph,
    text: str,
    font_name: str = "Times New Roman",
    size_pt: float = 11.0,
    base_bold: bool = False,
    base_italic: bool = False,
) -> None:
    """Parses inline ~subscript~ and *italic* segments cleanly into Times New Roman runs."""
    cleaned = text.replace("`", "")
    sub_parts = re.split(r"(~[^~]+~)", cleaned)
    for sp in sub_parts:
        if not sp:
            continue
        is_sub = sp.startswith("~") and sp.endswith("~") and len(sp) > 2
        inner_str = sp[1:-1] if is_sub else sp
        tokens = re.split(r"(\*[^*]+\*)", inner_str)
        for tok in tokens:
            if not tok:
                continue
            is_it = base_italic
            content = tok
            if tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
                content = tok[1:-1]
                is_it = True
            run = p.add_run(content)
            run.font.name = font_name
            run.font.size = Pt(size_pt)
            run.font.color.rgb = RGBColor(0, 0, 0)
            run.bold = base_bold
            run.italic = is_it
            if is_sub:
                run.font.subscript = True


def format_para(
    p: docx.text.paragraph.Paragraph,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    left_mm: float = 0.0,
    first_line_mm: float = 0.0,
    hanging_mm: float | None = None,
    before_pt: float = 0.0,
    after_pt: float = 0.0,
    line_spacing: float = 1.0,
    keep_with_next: bool = False,
) -> None:
    # Clear inherited Normal style hanging/leftChars quirks explicitly via XML & API
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(before_pt)
    pf.space_after = Pt(after_pt)
    pf.line_spacing = line_spacing
    pf.keep_with_next = keep_with_next
    pf.widow_control = True

    pPr = p._p.get_or_add_pPr()
    old_ind = pPr.find(qn("w:ind"))
    if old_ind is not None:
        pPr.remove(old_ind)
    ind = OxmlElement("w:ind")
    left_twips = int(round(left_mm * 56.6929))
    ind.set(qn("w:left"), str(left_twips))
    ind.set(qn("w:right"), "0")
    if hanging_mm is not None:
        hang_twips = int(round(hanging_mm * 56.6929))
        ind.set(qn("w:hanging"), str(hang_twips))
    else:
        fl_twips = int(round(first_line_mm * 56.6929))
        ind.set(qn("w:firstLine"), str(fl_twips))
    pPr.append(ind)


def set_cell_margins(cell, top_dxa: int = 55, bottom_dxa: int = 55, left_dxa: int = 75, right_dxa: int = 75) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top_dxa), ("bottom", bottom_dxa), ("left", left_dxa), ("right", right_dxa)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def apply_three_line_booktabs(table: docx.table.Table, has_footnote_row: bool = False) -> None:
    """Applies KONSTELASI P117 3-line horizontal booktabs (0.5 pt = sz 4, no vertical lines)."""
    tblPr = table._tbl.tblPr
    old_borders = tblPr.find(qn("w:tblBorders"))
    if old_borders is not None:
        tblPr.remove(old_borders)
    borders_xml = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders_xml)

    # Header bottom rule (0.5 pt = sz 4) + repeat header + cantSplit
    n_rows = len(table.rows)
    last_data_idx = (n_rows - 2) if has_footnote_row else (n_rows - 1)

    for r_idx, row in enumerate(table.rows):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if r_idx == 0:
            trPr.append(OxmlElement("w:tblHeader"))
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            old_cb = tcPr.find(qn("w:tcBorders"))
            if old_cb is not None:
                tcPr.remove(old_cb)
            if r_idx == 0:
                cb = parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    '<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                    '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                    '<w:left w:val="none"/><w:right w:val="none"/>'
                    "</w:tcBorders>"
                )
                tcPr.append(cb)
            elif has_footnote_row and r_idx == last_data_idx:
                cb = parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                    '<w:left w:val="none"/><w:right w:val="none"/>'
                    "</w:tcBorders>"
                )
                tcPr.append(cb)
            elif has_footnote_row and r_idx == n_rows - 1:
                cb = parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    '<w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
                    '<w:bottom w:val="none"/>'
                    '<w:left w:val="none"/><w:right w:val="none"/>'
                    "</w:tcBorders>"
                )
                tcPr.append(cb)


def add_table_konstelasi(doc: docx.Document, spec: dict) -> None:
    # Caption above table (P115)
    p_cap = doc.add_paragraph()
    format_para(p_cap, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before_pt=8.0, after_pt=3.0, keep_with_next=True)
    r_num = p_cap.add_run(spec["num"] + " ")
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(10.0)
    r_num.bold = True
    add_formatted_runs(p_cap, spec["caption"], size_pt=10.0)

    has_fn = bool(spec.get("footnote"))
    total_rows = 1 + len(spec["rows"]) + (1 if has_fn else 0)
    n_cols = len(spec["headers"])
    tbl = doc.add_table(rows=total_rows, cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False

    align_map = {
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
    }
    widths = [Mm(w) for w in spec["widths_mm"]]

    # Header row
    keep_whole_table = total_rows <= 12
    for c_idx, h_text in enumerate(spec["headers"]):
        cell = tbl.rows[0].cells[c_idx]
        cell.width = widths[c_idx]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, top_dxa=40, bottom_dxa=40, left_dxa=38, right_dxa=38)
        cp = cell.paragraphs[0]
        format_para(cp, align=align_map[spec["aligns"][c_idx]], before_pt=0.0, after_pt=0.0, line_spacing=1.0, keep_with_next=True)
        add_formatted_runs(cp, h_text, size_pt=8.2, base_bold=True)

    # Data rows
    for r_offset, row_vals in enumerate(spec["rows"], start=1):
        keep_row_next = keep_whole_table and (r_offset < total_rows - 1)
        for c_idx, val in enumerate(row_vals):
            cell = tbl.rows[r_offset].cells[c_idx]
            cell.width = widths[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top_dxa=28, bottom_dxa=28, left_dxa=38, right_dxa=38)
            cp = cell.paragraphs[0]
            format_para(cp, align=align_map[spec["aligns"][c_idx]], before_pt=0.0, after_pt=0.0, line_spacing=1.0, keep_with_next=keep_row_next)
            # Render superscript 'a' cleanly if cell ends with 'a' footnote marker
            if c_idx == 0 and val.endswith(")a"):
                add_formatted_runs(cp, val[:-1], size_pt=8.1, base_bold=True)
                rs = cp.add_run("a")
                rs.font.name = "Times New Roman"
                rs.font.size = Pt(8.1)
                rs.font.superscript = True
                rs.bold = True
            elif val == "INSUFFICIENTa":
                add_formatted_runs(cp, "INSUFFICIENT", size_pt=8.1)
                rs = cp.add_run("a")
                rs.font.name = "Times New Roman"
                rs.font.size = Pt(8.1)
                rs.font.superscript = True
            else:
                is_selected = "C = 0,3" in row_vals[0] and "[Acuan]" not in row_vals[0] and spec["num"] in ("Tabel 2.", "Tabel 4.")
                add_formatted_runs(cp, val, size_pt=8.1, base_bold=is_selected)

    # Optional table footnote row (P127: single merged cell below table, 9.5-10pt Times New Roman, alphabetic superscript)
    if has_fn:
        fn_row = tbl.rows[-1]
        merged = fn_row.cells[0]
        for c_idx in range(1, n_cols):
            merged = merged.merge(fn_row.cells[c_idx])
        merged.width = Mm(sum(spec["widths_mm"]))
        set_cell_margins(merged, top_dxa=42, bottom_dxa=15, left_dxa=25, right_dxa=25)
        fp = merged.paragraphs[0]
        format_para(fp, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before_pt=0.0, after_pt=3.0, line_spacing=1.0)
        fn_txt = spec["footnote"]
        if fn_txt.startswith("a "):
            rs = fp.add_run("a")
            rs.font.name = "Times New Roman"
            rs.font.size = Pt(9.0)
            rs.font.superscript = True
            add_formatted_runs(fp, " " + fn_txt[2:], size_pt=9.0)
        else:
            add_formatted_runs(fp, fn_txt, size_pt=9.0)

    apply_three_line_booktabs(tbl, has_footnote_row=has_fn)
    # Remove bottom border on table if footnote row exists (so the 3rd horizontal rule sits cleanly above the footnote!)
    if has_fn:
        b_el = tbl._tbl.tblPr.find(qn("w:tblBorders")).find(qn("w:bottom"))
        if b_el is not None:
            b_el.set(qn("w:val"), "none")


def add_figure_konstelasi(doc: docx.Document, spec: dict) -> None:
    p_img = doc.add_paragraph()
    format_para(p_img, align=WD_ALIGN_PARAGRAPH.CENTER, before_pt=8.0, after_pt=0.0, keep_with_next=True)
    run_img = p_img.add_run()
    run_img.add_picture(str(FIG_DIR / spec["file"]), width=Mm(spec["width_mm"]))

    # Caption below figure separated by 6 pt (P101)
    p_cap = doc.add_paragraph()
    format_para(p_cap, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before_pt=6.0, after_pt=8.0, line_spacing=1.0)
    r_num = p_cap.add_run(spec["num"] + " ")
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(10.0)
    r_num.bold = True
    add_formatted_runs(p_cap, spec["caption"], size_pt=10.0)


def add_equation_konstelasi(doc: docx.Document, eq_key: str) -> None:
    eq_text, eq_num, _ = EQUATIONS_SPEC[eq_key]
    p_eq = doc.add_paragraph()
    format_para(p_eq, align=WD_ALIGN_PARAGRAPH.LEFT, before_pt=5.0, after_pt=5.0, line_spacing=1.0)
    tabs = p_eq.paragraph_format.tab_stops
    tabs.add_tab_stop(Mm(79.6), WD_TAB_ALIGNMENT.CENTER)
    tabs.add_tab_stop(Mm(159.2), WD_TAB_ALIGNMENT.RIGHT)
    add_formatted_runs(p_eq, "\t" + eq_text + "\t" + eq_num, size_pt=10.5, base_italic=False)


def clean_unused_media_in_docx(docx_path: Path) -> None:
    """Removes unreferenced template sample WMF/OLE binaries so the copied template stays clean and compact."""
    tmp_path = docx_path.with_suffix(".clean.docx")
    with zipfile.ZipFile(docx_path, "r") as zin:
        rels_xml = zin.read("word/_rels/document.xml.rels").decode("utf-8", errors="ignore")
        keep_files = set()
        for name in zin.namelist():
            if name.startswith("word/media/") or name.startswith("word/embeddings/"):
                rel_target = name[len("word/"):]
                if rel_target not in rels_xml:
                    continue
            keep_files.add(name)
        with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for name in zin.namelist():
                if name in keep_files:
                    zout.writestr(name, zin.read(name))
    tmp_path.replace(docx_path)


def build_docx() -> None:
    # Copy official UAS/Template.docx first (never touch original!)
    shutil.copy2(TEMPLATE_PATH, DOCX_OUT)
    doc = docx.Document(str(DOCX_OUT))

    # Clear template instructional body elements while keeping w:sectPr intact
    body = doc._body._body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)

    # Configure Section 1: A4 (P018), 25.4 mm margins (1 inch), clear headers/footers per P021
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Mm(25.4)
    sec.bottom_margin = Mm(25.4)
    sec.left_margin = Mm(25.4)
    sec.right_margin = Mm(25.4)
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    for hp in list(sec.header.paragraphs):
        hp.text = ""
    for ht in list(sec.header.tables):
        ht._element.getparent().remove(ht._element)
    for fp in list(sec.footer.paragraphs):
        fp.text = ""
    for ft in list(sec.footer.tables):
        ft._element.getparent().remove(ft._element)

    # 1. Title: exact Template.docx spacing (79.4 pt before, 28.4 pt after)
    p_title = doc.add_paragraph()
    format_para(p_title, align=WD_ALIGN_PARAGRAPH.LEFT, before_pt=79.4, after_pt=28.4, line_spacing=1.12, keep_with_next=True)
    add_formatted_runs(p_title, TITLE, size_pt=17.0, base_bold=True)

    # 2. Author: indented 25 mm, 11 pt Times New Roman Bold, F Hifziansyah*1 (P002, P058, sa=6.0 pt)
    p_auth = doc.add_paragraph()
    format_para(p_auth, align=WD_ALIGN_PARAGRAPH.LEFT, left_mm=25.0, before_pt=0.0, after_pt=6.0, keep_with_next=True)
    add_formatted_runs(p_auth, AUTHOR_LINE_KONSTELASI, size_pt=11.0, base_bold=True)
    r_sup = p_auth.add_run("*1")
    r_sup.font.name = "Times New Roman"
    r_sup.font.size = Pt(11.0)
    r_sup.bold = True
    r_sup.font.superscript = True

    # 3. Affiliation: indented 25 mm, 11 pt Times New Roman (P003, P060, sa=6.0 pt)
    p_aff = doc.add_paragraph()
    format_para(p_aff, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left_mm=25.0, before_pt=0.0, after_pt=6.0, keep_with_next=True)
    r_a1 = p_aff.add_run("1")
    r_a1.font.name = "Times New Roman"
    r_a1.font.size = Pt(11.0)
    r_a1.font.superscript = True
    add_formatted_runs(p_aff, AFFILIATION_TEXT, size_pt=11.0)

    # 4. E-mail: indented 25 mm, 11 pt Times New Roman (P007, sa=6.0 pt)
    p_em = doc.add_paragraph()
    format_para(p_em, align=WD_ALIGN_PARAGRAPH.LEFT, left_mm=25.0, before_pt=0.0, after_pt=6.0, keep_with_next=True)
    add_formatted_runs(p_em, f"E-mail: {EMAIL_TEXT}", size_pt=11.0)
    r_em_sup = p_em.add_run("*1")
    r_em_sup.font.name = "Times New Roman"
    r_em_sup.font.size = Pt(11.0)
    r_em_sup.font.superscript = True

    # 5. Abstrak (ID) & Kata kunci: 10 pt Times New Roman, indented 25 mm (P009, P010, sa=6.0 pt)
    p_ab_id = doc.add_paragraph()
    format_para(p_ab_id, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left_mm=25.0, before_pt=0.0, after_pt=6.0, line_spacing=1.0)
    r_ab_lbl = p_ab_id.add_run("Abstrak. ")
    r_ab_lbl.font.name = "Times New Roman"
    r_ab_lbl.font.size = Pt(10.0)
    r_ab_lbl.bold = True
    add_formatted_runs(p_ab_id, ABSTRAK_ID, size_pt=10.0)

    p_kw_id = doc.add_paragraph()
    format_para(p_kw_id, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left_mm=25.0, before_pt=0.0, after_pt=6.0, line_spacing=1.0)
    r_kw_lbl = p_kw_id.add_run("Kata kunci: ")
    r_kw_lbl.font.name = "Times New Roman"
    r_kw_lbl.font.size = Pt(10.0)
    r_kw_lbl.bold = True
    add_formatted_runs(p_kw_id, KATA_KUNCI_ID, size_pt=10.0)

    # 6. Abstract (EN) & Keywords: 10 pt Times New Roman Italic, indented 25 mm (P011, P012, sa=6.0 pt; 10 mm total before Sec 1)
    p_ab_en = doc.add_paragraph()
    format_para(p_ab_en, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left_mm=25.0, before_pt=0.0, after_pt=6.0, line_spacing=1.0)
    r_abe_lbl = p_ab_en.add_run("Abstract. ")
    r_abe_lbl.font.name = "Times New Roman"
    r_abe_lbl.font.size = Pt(10.0)
    r_abe_lbl.bold = True
    r_abe_lbl.italic = True
    add_formatted_runs(p_ab_en, ABSTRACT_EN.replace("*", ""), size_pt=10.0, base_italic=True)

    p_kw_en = doc.add_paragraph()
    format_para(p_kw_en, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left_mm=25.0, before_pt=0.0, after_pt=6.0, line_spacing=1.0)
    r_kwe_lbl = p_kw_en.add_run("Keywords: ")
    r_kwe_lbl.font.name = "Times New Roman"
    r_kwe_lbl.font.size = Pt(10.0)
    r_kwe_lbl.bold = True
    r_kwe_lbl.italic = True
    add_formatted_runs(p_kw_en, KEYWORDS_EN, size_pt=10.0, base_italic=True)

    def add_section_heading(title_text: str, before_pt: float = 12.0) -> None:
        ph = doc.add_paragraph()
        format_para(ph, align=WD_ALIGN_PARAGRAPH.LEFT, before_pt=before_pt, after_pt=0.0, keep_with_next=True)
        add_formatted_runs(ph, title_text, size_pt=11.0, base_bold=True)

    def add_subsection_heading(title_text: str) -> None:
        # KONSTELASI Table 2: Subsection = 11 point Times Italic, 1 line space before, 0 space after
        ph = doc.add_paragraph()
        format_para(ph, align=WD_ALIGN_PARAGRAPH.LEFT, before_pt=12.0, after_pt=0.0, keep_with_next=True)
        add_formatted_runs(ph, title_text, size_pt=11.0, base_italic=True)

    def add_body_paragraphs(items: Iterable[str]) -> None:
        is_first = True
        for item in items:
            if item in EQUATIONS_SPEC:
                add_equation_konstelasi(doc, item)
                is_first = True  # Paragraph right after displayed equation flush left
                continue
            pb = doc.add_paragraph()
            format_para(
                pb,
                align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                first_line_mm=0.0 if is_first else 5.0,
                before_pt=0.0,
                after_pt=0.0,
                line_spacing=1.0,
            )
            add_formatted_runs(pb, item, size_pt=11.0)
            is_first = False

    def render_artifacts(art) -> None:
        if not art:
            return
        keys = (art,) if isinstance(art, str) else art
        for k in keys:
            if k in FIGURES_SPEC:
                add_figure_konstelasi(doc, FIGURES_SPEC[k])
            elif k in TABLES_SPEC:
                add_table_konstelasi(doc, TABLES_SPEC[k])

    # Section 1: Pendahuluan (no subheadings per P023; 6.0 + 22.35 = 28.35 pt = 10 mm total space after Keywords)
    add_section_heading("1. Pendahuluan", before_pt=22.35)
    add_body_paragraphs(PENDAHULUAN_PARAS)

    # Section 2: Metode
    add_section_heading("2. Metode", before_pt=12.0)
    for sub_title, plist, art in METODE_SECTIONS:
        add_subsection_heading(sub_title)
        add_body_paragraphs(plist)
        render_artifacts(art)

    # Section 3: Hasil dan Pembahasan
    add_section_heading("3. Hasil dan Pembahasan", before_pt=12.0)
    for sub_title, plist, art in HASIL_SECTIONS:
        add_subsection_heading(sub_title)
        add_body_paragraphs(plist)
        render_artifacts(art)

    # Section 4: Kesimpulan
    add_section_heading("4. Kesimpulan", before_pt=12.0)
    add_body_paragraphs(KESIMPULAN_PARAS)

    # Referensi (unnumbered heading per P037/P041, IEEE hanging indent 10 mm)
    add_section_heading("Referensi", before_pt=12.0)
    for ref_line in REFERENCES_IEEE:
        pr = doc.add_paragraph()
        format_para(
            pr,
            align=WD_ALIGN_PARAGRAPH.JUSTIFY,
            left_mm=9.0,
            hanging_mm=9.0,
            before_pt=0.0,
            after_pt=0.5,
            line_spacing=1.0,
        )
        pr.paragraph_format.tab_stops.add_tab_stop(Mm(9.0), WD_TAB_ALIGNMENT.LEFT)
        add_formatted_runs(pr, ref_line, size_pt=10.0)

    doc.save(str(DOCX_OUT))
    clean_unused_media_in_docx(DOCX_OUT)
    print(f"Built Word manuscript on KONSTELASI template: {DOCX_OUT} ({DOCX_OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    refresh_tables_from_csv()
    verify_text_constraints()
    build_markdown()
    build_docx()
