"""Membangun Artikel_Ilmiah_UAS_Final.md dan Artikel_Ilmiah_UAS_Final.docx dari satu sumber teks terverifikasi di atas salinan resmi UAS/Template.docx (Jurnal KONSTELASI SINTA 4)."""
from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path
from typing import Iterable

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Mm, Pt, RGBColor

WORKSPACE = Path(r"c:\fadli\smt5\mesin-learning")
TEMPLATE_PATH = WORKSPACE / "UAS" / "Template.docx"
OUT_DIR = WORKSPACE / "UAS" / "output"
MANUSCRIPT_DIR = OUT_DIR / "manuscript"
FIG_DIR = OUT_DIR / "figures"
MANUSCRIPT_DIR.mkdir(parents=True, exist_ok=True)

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
    "Putus studi pada perguruan tinggi menurunkan efisiensi pendidikan, tetapi model peringatan dini sering terkendala "
    "kebocoran waktu akibat masuknya nilai semester lanjut. Penelitian ini membandingkan kinerja prediktif, kalibrasi "
    "probabilitas, kestabilan validasi, keterjelasan, dan waktu komputasi antara Regresi Logistik, pohon keputusan tunggal, "
    "ansambel pohon (*Random Forest* dan *Gradient Boosting*), serta *Multilayer Perceptron* (*MLP*) menggunakan 28 fitur "
    "akhir Semester Pertama pada dataset *Predict Students' Dropout and Academic Success* (4.424 mahasiswa: 1.421 *Dropout*, "
    "2.209 *Graduate*, 794 *Enrolled*). Seluruh prapemrosesan dibungkus dalam *pipeline* dan dievaluasi melalui validasi silang "
    "berstrata lima lipatan pada data pengembangan (3.539 observasi) dengan *Nested Cross-Validation*, diikuti pengujian satu "
    "kali pada data uji terkunci (885 observasi). Pada validasi silang, *Gradient Boosting* mencapai *Average Precision* "
    "0,8226 ± 0,0229, praktis setara dengan Regresi Logistik *C* = 0,3 sebesar 0,8219 ± 0,0218 namun memerlukan waktu pelatihan "
    "tunggal 24,8 kali lebih lama, mengungguli *Random Forest* (0,8145 ± 0,0107), *MLP* (0,7939 ± 0,0127), dan pohon tunggal "
    "(0,7492 ± 0,0232). Pada data uji, Regresi Logistik *C* = 0,3 meraih *Average Precision* 0,8328, *ROC-AUC* 0,8938, "
    "*F1-score* 0,7171, dan *Brier Score* 0,1161. Sebanyak 65,79% hingga 83,33% positif palsu berasal dari mahasiswa *Enrolled* "
    "yang tersensor kanan, sehingga model linear terregularisasi direkomendasikan untuk skrining pendampingan akademik awal."
)

KATA_KUNCI_ID = (
    "prediksi dini dropout; regresi logistik; ansambel pohon; multilayer perceptron; pembelajaran mesin pendidikan"
)

ABSTRACT_EN = (
    "Student dropout in higher education reduces institutional efficiency, yet early warning models often suffer from temporal "
    "leakage when including later-semester grades. This study compares predictive discrimination, probability calibration, "
    "validation stability, interpretability, and training time across Logistic Regression, single Decision Trees, tree ensembles "
    "(Random Forest and Gradient Boosting), and Multilayer Perceptron (MLP) using 28 first-semester features from the Predict "
    "Students' Dropout and Academic Success dataset (4,424 students: 1,421 Dropout, 2,209 Graduate, 794 Enrolled). All "
    "preprocessing transforms were encapsulated inside a pipeline and evaluated via five-fold stratified cross-validation on "
    "the development set (3,539 observations) with Nested Cross-Validation tuning, followed by one evaluation on the locked test "
    "set (885 observations). In cross-validation, tuned Gradient Boosting achieved 0.8226 ± 0.0229 Average Precision, virtually "
    "tied with L2-regularized Logistic Regression (C = 0.3) at 0.8219 ± 0.0218 while requiring 24.8 times longer single-fit "
    "time, outperforming Random Forest (0.8145 ± 0.0107), MLP (0.7939 ± 0.0127), and single Decision Trees (0.7492 ± 0.0232). "
    "On the test set, Logistic Regression (C = 0.3) achieved 0.8328 Average Precision, 0.8938 ROC-AUC, 0.7171 F1-score, and "
    "0.1161 Brier Score. Because 65.79% to 83.33% of false positives across models originated from right-censored Enrolled "
    "students, regularized linear screening is recommended for human-guided academic advising."
)

KEYWORDS_EN = (
    "early dropout prediction; logistic regression; tree ensembles; multilayer perceptron; educational data mining"
)


# Note on markup inside paragraphs: *italic* segments are parsed into italic runs automatically!
PENDAHULUAN_PARAS = [
    (
        "Putus studi (*dropout*) pada jenjang pendidikan tinggi menimbulkan kerugian berlapis bagi mahasiswa, perguruan tinggi, "
        "dan pengelolaan sumber daya pendidikan. Mahasiswa yang berhenti sebelum menyelesaikan program sarjana kehilangan investasi "
        "waktu serta biaya pendidikan, sedangkan institusi menghadapi penurunan angka kelulusan tepat waktu dan pemborosan kapasitas "
        "pembelajaran [1], [2]. Upaya pencegahan putus studi menuntut identifikasi risiko sedini mungkin karena intervensi konseling "
        "dan bimbingan belajar paling efektif diberikan sebelum mahasiswa terputus dari kegiatan perkuliahan pada tahun kedua [2], [3]. "
        "Kebutuhan operasional tersebut mendorong pengembangan *early warning system* berbasis *Educational Data Mining* (*EDM*) yang "
        "memanfaatkan rekam administratif pendaftaran, latar belakang sosial-ekonomi, dan capaian akademik semester awal untuk "
        "membantu dosen wali memprioritaskan pendampingan [1], [3]."
    ),
    (
        "Kajian terdahulu dalam prediksi risiko putus studi menunjukkan bahwa akurasi model sangat bergantung pada titik waktu "
        "pengamatan dan disiplin pemilihan fitur. Berens, Schneider, Görtz, Oster, dan Burghoff [4] mengevaluasi data administratif "
        "perguruan tinggi di Jerman menggunakan regresi logistik, pohon keputusan, dan jaringan saraf, lalu menemukan bahwa "
        "daya prediksi meningkat tajam segera setelah nilai ujian semester pertama tersedia. Temuan senada dilaporkan oleh Kemper, "
        "Vorhoff, dan Wigger [5] yang membandingkan regresi logistik dengan pohon keputusan pada data ujian semester awal dan "
        "menunjukkan bahwa kedua metode mampu memisahkan mahasiswa bertahan dan putus studi dengan selisih akurasi yang sempit. "
        "Fernández-García, Preciado, Melchor, Rodríguez-Echeverría, Conejero, dan Sánchez-Figueroa [6] memisahkan eksperimen "
        "prediksi ke dalam beberapa tahap studi agar variabel semester lanjut tidak mencemari prediksi tahap awal. Pada konteks "
        "pendidikan tinggi Portugal, Martins, Tolledo, Machado, Baptista, dan Realinho [7] serta Realinho, Machado, Baptista, dan "
        "Martins [8] menghimpun dataset multi-program studi berjumlah 4.424 mahasiswa yang kemudian banyak diadopsi dalam studi "
        "komparatif pembelajaran mesin [9], [10], [11]. Namun, sebagian studi klasifikasi pada data akademik masih menggabungkan "
        "indikator capaian Semester Kedua atau variabel pembayaran tanpa cap waktu pembaruan yang jelas ke dalam model peringatan "
        "dini. Masuknya informasi yang belum terbentuk pada titik prediksi akhir Semester Pertama menyebabkan kebocoran waktu "
        "(*temporal data leakage*), sehingga estimasi kinerja model di laboratorium menjadi lebih optimistis dibandingkan kondisi "
        "penerapan nyata saat semester kedua belum berjalan."
    ),
    (
        "Dari perspektif keluarga algoritma pada data tabular berukuran sedang, perdebatan mengenai apakah model nonlinier kompleks "
        "selalu mengungguli model linear terregularisasi masih menjadi persoalan sentral. Pohon keputusan tunggal mudah ditelusuri "
        "melalui aturan bercabang, tetapi memiliki varians tinggi terhadap perubahan kecil sampel pelatihan. Breiman [12] mengatasi "
        "ketidakstabilan tersebut melalui *Random Forest* berbasis agregasi *bootstrap* (*bagging*), sedangkan Friedman [13] "
        "memperkenalkan *Gradient Boosting Machine* yang membangun ansambel pohon dangkal secara sekuensial untuk mengoreksi galat "
        "residual. Di sisi lain, studi tolok ukur data tabular terkini oleh Shwartz-Ziv dan Armon [14], Grinsztajn, Oyallon, dan "
        "Varoquaux [15], serta survei Borisov, Leemann, Seßler, Haug, Pawelczyk, dan Kasneci [16] menunjukkan bahwa jaringan saraf "
        "seperti *Multilayer Perceptron* (*MLP*) sering kali tidak melampaui model berbasis pohon maupun model klasik pada data "
        "tabular heterogen karena bias induktif rotasi dan kecenderungan menghaluskan batas keputusan diskret. Ketika variabel "
        "kategorikal nominal direpresentasikan melalui *one-hot encoding* berdampingan dengan indikator kelulusan mata kuliah "
        "semester pertama yang bersifat monotonik terhadap peluang bertahan, keunggulan ansambel pohon dan *MLP* atas Regresi "
        "Logistik berpenalti *L2* tidak dapat diasumsikan tanpa pengujian empiris yang setara."
    ),
    (
        "Keandalan eksperimen komparatif pada domain pendidikan juga ditentukan oleh pencegahan kebocoran prapemrosesan, ketepatan "
        "metrik evaluasi, kalibrasi probabilitas, dan audit dampak antarkelompok mahasiswa. Kapoor dan Narayanan [17] mendokumentasikan "
        "bahwa perhitungan statistik standarisasi atau imputasi di luar lipatan validasi silang serta pemakaian berulang himpunan "
        "uji untuk memilih model merupakan sumber utama kegagalan reproduksibilitas ilmiah. Selain itu, Vabalas, Gowen, Poliakoff, "
        "dan Casson [18] membuktikan bahwa penyetelan *hyperparameter* menggunakan validasi silang biasa (*flat cross-validation*) "
        "tanpa pemisahan lipatan dalam (*Nested Cross-Validation*) menghasilkan bias optimisme pada skor validasi. Dari sisi metrik, "
        "Saito dan Rehmsmeier [19] menunjukkan bahwa pada distribusi kelas yang timpang, kurva *Precision-Recall* dan *Average "
        "Precision* (*AP*) lebih peka mendeteksi lonjakan positif palsu dibandingkan *Area Under the ROC Curve* (*ROC-AUC*) yang "
        "terdongkrak oleh banyaknya negatif benar. Untuk mendukung keputusan bimbingan akademik, skor keluaran model juga perlu "
        "terkalibrasi sebagai estimasi peluang risiko yang dinilai melalui *Brier Score* [20], memiliki keterjelasan mekanisme "
        "prediksi bagi dosen pembimbing akademik [21], serta diaudit lintas subkelompok demografis agar ketimpangan sensitivitas "
        "deteksi tidak tertutup oleh satu angka akurasi agregat [22]."
    ),
    (
        "Berdasarkan sintesis literatur tersebut, kesenjangan penelitian yang ditangani dalam studi ini terletak pada belum adanya "
        "evaluasi komparatif yang secara simultan mengunci batas fitur murni pada akhir Semester Pertama, mengisolasi prapemrosesan "
        "dan penyetelan *hyperparameter* melalui *Nested Cross-Validation*, serta mengaudit mekanisme kesalahan akibat penyensoran "
        "kanan (*right-censoring*) kelas *Enrolled* lintas keluarga algoritma pada dataset publik pendidikan tinggi Portugal [8]. "
        "Dalam dataset tersebut, sebanyak 17,95% mahasiswa masih berstatus *Enrolled* (aktif kuliah dan belum memiliki hasil akhir "
        "kelulusan maupun putus studi) ketika pengumpulan data ditutup, tetapi sering digabungkan begitu saja ke dalam kelas "
        "bukan-*dropout* tanpa pemeriksaan dampak kesalahan klasifikasi. Penelitian ini bertujuan untuk: (1) membandingkan secara "
        "adil kinerja diskriminasi, kalibrasi probabilitas, kecenderungan *overfitting*, dan biaya waktu komputasi antara *baseline* "
        "proporsi kelas, Regresi Logistik, pohon keputusan tunggal, ansambel pohon (*Random Forest* dan *Gradient Boosting*), serta "
        "*MLP* pada 28 fitur terbatas akhir Semester Pertama; (2) menguji apakah peningkatan kompleksitas nonlinier memberikan "
        "keunggulan empiris yang konsisten atas model linear terregularisasi pada validasi silang maupun himpunan uji terkunci; "
        "dan (3) menganalisis pola kesalahan lintas keluarga model, ketidakpastian performa subkelompok demografis, serta sensitivitas "
        "populasi tanpa kelas *Enrolled* sebagai dasar perumusan batas etika penggunaan sistem skrining akademik."
    ),
]


METODE_SECTIONS = [
    (
        "2.1. Sumber Data, Karakteristik Populasi, dan Definisi Target",
        [
            (
                "Penelitian ini menerapkan desain eksperimen komparatif kuantitatif menggunakan dataset publik *Predict Students' "
                "Dropout and Academic Success* dari UCI Machine Learning Repository (ID 697, lisensi *CC BY 4.0*) [8], [23]. Data "
                "dikumpulkan dari catatan administratif dan akademik mahasiswa program sarjana lintas bidang studi (agronomi, desain, "
                "pendidikan, keperawatan, jurnalistik, manajemen, layanan sosial, dan teknologi) pada *Polytechnic Institute of "
                "Portalegre*, Portugal [8]. Pemeriksaan integritas berkas mentah (`dataset-asli.csv`, *hash* SHA-256 LF "
                "`19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`) mengonfirmasi 4.424 baris observasi dan 37 kolom "
                "asli tanpa nilai hilang (*missing value* = 0) serta tanpa duplikasi baris identik. Satu karakter tab bawaan pada "
                "ujung nama kolom `Daytime/evening attendance` dinormalisasi di memori saat pemuatan tanpa memodifikasi berkas mentah. "
                "Audit variabel makroekonomi (`Unemployment rate`, `Inflation rate`, dan `GDP`) mencatat tepat sepuluh kombinasi unik "
                "nilai indikator ekonomi di dalam dataset, tetapi sumber publik tidak menyertakan kolom nomor induk mahasiswa berulang "
                "maupun tahun pendaftaran eksplisit sehingga setiap baris diperlakukan sebagai satu unit analisis mahasiswa."
            ),
            (
                "Kolom sasaran asli (`Target`) terdiri atas tiga kategori status akademik pada akhir jendela pengamatan institusi, "
                "yaitu *Graduate* sebanyak 2.209 mahasiswa (49,93%), *Dropout* sebanyak 1.421 mahasiswa (32,12%), dan *Enrolled* "
                "sebanyak 794 mahasiswa (17,95%) sebagaimana divisualisasikan pada gambar 1(a). Sesuai tujuan deteksi dini risiko "
                "putus studi, target dipetakan ke dalam klasifikasi biner dengan `label_dropout = 1` untuk *Dropout* (32,12%) dan "
                "`label_dropout = 0` untuk gabungan *Graduate* serta *Enrolled* (67,88%). Penggabungan tersebut mengandung batasan "
                "metodologis berupa penyensoran kanan (*right-censoring*) karena mahasiswa berstatus *Enrolled* masih aktif menempuh "
                "studi dan hasil akhir kelulusannya belum teramati saat pengumpulan data berakhir. Sebagaimana tampak pada gambar 1(b), "
                "distribusi jumlah mata kuliah yang berhasil dilulusi pada Semester Pertama (`Curricular units 1st sem (approved)`) "
                "pada kelompok *Enrolled* berada di antara kelompok *Dropout* (median 2 mata kuliah) dan *Graduate* (median 6 mata "
                "kuliah). Oleh karena itu, model memprediksi status *Dropout* tercatat lawan bukan-*Dropout* pada titik tutup data, "
                "bukan memprediksi kepastian kelulusan akhir."
            ),
        ],
        "FIG1",
    ),
    (
        "2.2. Pembatasan Fitur Akhir Semester Pertama dan Pipeline Prapemrosesan",
        [
            (
                "Titik waktu operasional prediksi ditetapkan tepat setelah nilai Semester Pertama diumumkan dan sebelum perkuliahan "
                "Semester Kedua berlangsung. Berdasarkan audit ketersediaan informasi terhadap seluruh 37 kolom dataset yang dirangkum "
                "pada tabel 1, sebanyak enam kolom capaian akademik Semester Kedua dikeluarkan seluruhnya karena merepresentasikan "
                "kejadian masa depan yang belum ada pada titik prediksi. Dua variabel administratif pembayaran biaya kuliah (`Debtor` "
                "dan `Tuition fees up to date`) juga dikeluarkan secara konservatif karena dokumentasi sumber data tidak mencantumkan "
                "cap waktu apakah status tunggakan tersebut direkam pada akhir Semester Pertama atau diperbarui hingga mahasiswa keluar "
                "pada tahun berikutnya [8], [23]. Keputusan pengeluaran kedelapan prediktor tersebut semata-mata didasarkan pada "
                "pencegahan *temporal data leakage* [17], bukan asumsi bahwa variabel pembayaran tidak berhubungan dengan putus studi."
            ),
            (
                "Penyaringan tersebut menyisakan tepat 28 fitur prediktor yang sah secara kronologis, terdiri atas 13 fitur numerik "
                "(usia saat masuk, nilai masuk, nilai kualifikasi sebelumnya, urutan pilihan pendaftaran, enam indikator beban dan "
                "capaian mata kuliah Semester Pertama, serta tiga indikator makroekonomi), 6 fitur biner berkode `{0, 1}` (jenis "
                "kelamin, waktu kuliah siang/malam, status pindahan, kebutuhan khusus pendidikan, penerima beasiswa, dan mahasiswa "
                "internasional), serta 9 fitur kategorikal nominal berkode bilangan bulat tak berurutan (status pernikahan, jalur "
                "pendaftaran, program studi, kualifikasi sebelumnya, kewarganegaraan, serta pendidikan dan pekerjaan orang tua). "
                "Untuk mencegah kesalahan perlakuan kode kategori nominal sebagai besaran berurutan, seluruh prapemrosesan dibungkus "
                "di dalam `Pipeline` dan `ColumnTransformer` menggunakan pustaka `scikit-learn` [24]. Cabang numerik menerapkan "
                "`SimpleImputer(strategy='median')` diikuti `StandardScaler()`; cabang biner menerapkan "
                "`SimpleImputer(strategy='most_frequent')` tanpa penskalaan ulang; sedangkan cabang kategorikal nominal menerapkan "
                "`SimpleImputer(strategy='most_frequent')` diikuti `OneHotEncoder(handle_unknown='ignore', sparse_output=False)`. "
                "Transformasi ini memetakan 28 fitur mentah menjadi matriks 213 fitur pada data pengembangan, dan seluruh parameter "
                "imputasi, rata-rata, simpangan baku, maupun kamus kategori hanya dipelajari dari bagian data latih di dalam setiap "
                "lipatan validasi."
            ),
        ],
        "TBL1",
    ),
    (
        "2.3. Pembagian Data, Kandidat Model Lintas Keluarga, dan Nested Cross-Validation",
        [
            (
                "Dataset dibagi secara berstrata terhadap label asli menggunakan benih acak terkunci (`SEED = 42`) menjadi 80% "
                "*Development Set* (`n = 3.539`; terdiri atas 1.137 *Dropout* [32,13%], 1.767 *Graduate*, dan 635 *Enrolled*) serta "
                "20% *Test Set* terkunci (`n = 885`; terdiri atas 284 *Dropout* [32,09%], 442 *Graduate*, dan 159 *Enrolled*). "
                "Sebagai wujud transparansi riwayat penelitian, partisi *Test Set* (`n = 885`) tersebut mempertahankan indeks baris "
                "yang sama dengan rangkaian eksperimen tahap pengembangan awal proyek ini (eksplorasi ambang kalibrasi linear dan "
                "penyetelan awal regularisasi). Meskipun seluruh penyetelan ansambel pohon dan pemilihan model pada penelitian ini "
                "dijalankan murni di dalam *Development Set* tanpa menyentuh *Test Set*, skor pada *Test Set* dilaporkan secara jujur "
                "sebagai evaluasi akhir pada partisi uji terkunci historis, bukan sebagai *blind test* kohort eksternal yang sama "
                "sekali belum pernah dievaluasi [17]."
            ),
            (
                "Pada *Development Set* (`n = 3.539`), sepuluh konfigurasi yang mewakili satu *baseline* dan empat keluarga algoritma "
                "pembelajaran mesin dibandingkan menggunakan pembagian `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` "
                "yang identik di setiap lipatan: (1) `DummyClassifier(strategy='prior')` sebagai batas bawah tanpa pembelajaran fitur; "
                "(2) Regresi Logistik konfigurasi bawaan (`C = 1,0`, penalti *L2*, pengoptimal `lbfgs`, `max_iter = 2000`) dan "
                "konfigurasi terregularisasi `C = 0,3`; (3) pohon keputusan tunggal `DecisionTreeClassifier` bawaan tanpa batas "
                "kedalaman serta varian terregularisasi melalui *Nested Cross-Validation* (lipatan dalam `StratifiedKFold` 3-lipatan "
                "dengan `GridSearchCV` berorientasi *Average Precision* atas 24 kombinasi `max_depth` pada `{3, 4, 5, 6, 8, None}` "
                "dan `min_samples_leaf` pada `{5, 10, 20, 40}`); (4) ansambel *bagging* `RandomForestClassifier` [12] bawaan "
                "(`n_estimators = 200`) serta varian *Nested Cross-Validation* atas 18 kombinasi (`n_estimators = 200`, `max_depth` "
                "pada `{8, 12, None}`, `min_samples_leaf` pada `{2, 5, 10}`, dan `max_features` pada `{'sqrt', 0,3}`); (5) ansambel "
                "*boosting* sekuensial `GradientBoostingClassifier` [13] bawaan (`n_estimators = 100`, `learning_rate = 0,1`, "
                "`max_depth = 3`) serta varian *Nested Cross-Validation* atas 24 kombinasi (`n_estimators` pada `{100, 200}`, "
                "`learning_rate` pada `{0,05, 0,1}`, `max_depth` pada `{2, 3, 4}`, dan `min_samples_leaf` pada `{5, 15}`); serta "
                "(6) jaringan saraf umpan-maju `MLPClassifier` berarsitektur satu lapisan tersembunyi 32 neuron aktivasi *ReLU*, "
                "pengoptimal `adam` (`alpha = 0,0001`, `learning_rate_init = 0,001`, `batch_size = 200`, `max_iter = 500`), dan "
                "penghentian dini otomatis (`early_stopping = True`, `validation_fraction = 0,10`, `n_iter_no_change = 15`). "
                "Skema *Nested Cross-Validation* pada ketiga model berbasis pohon menjamin pemilihan *hyperparameter* berlangsung "
                "murni di dalam lipatan latih luar sehingga skor validasi luar bebas dari bias optimisme seleksi [18]. Khusus pada "
                "`Pipeline` `MLPClassifier` standar di `scikit-learn`, tahap `ColumnTransformer` dipelajari pada seluruh lipatan "
                "latih luar sebelum `MLPClassifier` memisahkan 10% sampel internal untuk memantau *early stopping*; dengan demikian, "
                "lipatan validasi luar tetap terisolasi sepenuhnya dari pembelajaran prapemrosesan, tetapi validasi internal *MLP* "
                "tidak sepenuhnya terpisah dari statistik penskalaan lipatan latih luar."
            ),
        ],
        None,
    ),
    (
        "2.4. Metrik Evaluasi, Benchmark Komputasi, Audit Subkelompok, dan Reproduksibilitas",
        [
            (
                "Mengingat kelas *Dropout* mencakup sekitar sepertiga populasi (32,12%), metrik utama pemilihan model ditetapkan pada "
                "*Average Precision* (*AP*) yang merangkum kurva *Precision-Recall* lintas seluruh ambang probabilitas tanpa "
                "interpolasi optimistis [19], sebagaimana dirumuskan pada persamaan (1):"
            ),
            "EQ1",
            (
                "dengan *R*~*k*~ dan *P*~*k*~ menyatakan nilai *Recall* serta *Precision* pada ambang berurut ke-*k* (dengan *R*~0~ = 0). "
                "Kualitas kalibrasi probabilitas prediksi *p*~*i*~ terhadap label aktual *y*~*i*~ pada *N* pengamatan diukur menggunakan "
                "*Brier Score* (*BS*) [20] menurut persamaan (2), dengan nilai lebih rendah menandakan estimasi peluang risiko yang "
                "lebih akurat:"
            ),
            "EQ2",
            (
                "Sebagai pendamping, dilaporkan pula *ROC-AUC* serta metrik klasifikasi titik pada ambang seragam 0,50 yang meliputi "
                "*Precision*, *Recall*, *Specificity*, *F1-score*, *Accuracy*, dan *Balanced Accuracy*. Seluruh rata-rata dan "
                "simpangan baku sampel antarelipatan (`ddof = 1`) dihitung pada presisi *floating-point* penuh sebelum dibulatkan "
                "empat angka desimal pada pelaporan."
            ),
            (
                "Untuk menilai ketidakpastian estimasi performa pada audit subkelompok demografis (*Gender*, status beasiswa, kelompok "
                "usia pendaftaran, status pindahan, dan status internasional) yang memiliki ukuran sampel kecil, setiap proporsi "
                "*Recall* (`TP / [TP + FN]`) dan *False Positive Rate* (`FP / [FP + TN]`) dilengkapi selang kepercayaan Wilson 95% "
                "(`z = 1,96`) [25] sesuai persamaan (3):"
            ),
            "EQ3",
            (
                "dengan *p\u0302* adalah proporsi teramati dan *m* adalah penyebut kasus aktual masing-masing metrik. Subkelompok "
                "diberi penanda operasional `SCREENING_OK` hanya apabila memiliki total sampel minimal 50 serta minimal 30 kasus "
                "positif dan 30 kasus negatif; selebihnya dilabeli `INSUFFICIENT_EVIDENCE` agar fluktuasi sampel kecil tidak "
                "ditafsirkan secara berlebihan sebagai bukti bias kausal [22]. Selain eksperimen utama, dijalankan pula analisis "
                "sensitivitas eksploratif menggunakan *Nested Cross-Validation* pada subset partisi terkunci tanpa kelas *Enrolled* "
                "(*Dropout* lawan *Graduate*, `n_dev = 2.904`, `n_test = 726`). Pengukuran waktu pelatihan dan prediksi tunggal "
                "(*single-fit*, `n_jobs = 1`) diulang lima kali menggunakan `time.perf_counter()` dalam satu sesi terkendali pada "
                "prosesor `AMD Ryzen 7 7435HS` (Windows 11, `Python 3.14.5`, `numpy 2.4.4`, `pandas 3.0.6`, `scikit-learn 1.9.1`). "
                "Seluruh kode modular, konfigurasi benih acak, `requirements-lock.txt` dari lingkungan virtual bersih, serta 18 "
                "pengujian unit otomatis diverifikasi ulang dari ekstraksi *clean-room* dengan selisih metrik maksimum `0,000e+00`."
            ),
        ],
        None,
    ),
]


HASIL_SECTIONS = [
    (
        "3.1. Perbandingan Kinerja Validasi Silang, Overfitting, dan Biaya Komputasi",
        [
            (
                "Hasil evaluasi adil sepuluh konfigurasi model pada `5-fold StratifiedKFold` di atas *Development Set* (`n = 3.539`) "
                "disajikan pada tabel 2 dan divisualisasikan pada gambar 2. *Baseline* `DummyClassifier (prior)` memperoleh *Mean CV "
                "AP* sebesar 0,3213 ± 0,0007, *ROC-AUC* 0,5000, dan *Brier Score* 0,2181 yang merefleksikan prevalensi dasar kelas "
                "*Dropout*. Seluruh sembilan konfigurasi pembelajar melampaui *baseline* tersebut secara konsisten di kelima lipatan, "
                "tetapi memperlihatkan perilaku generalisasi dan efisiensi komputasi yang sangat berbeda antarkeluarga algoritma."
            ),
            (
                "Pada keluarga model berbasis pohon, `DecisionTree (default)` tanpa pembatasan kedalaman mengalami *overfitting* "
                "berat: model menghafal seluruh lipatan pelatihan hingga *Mean Train AP* mencapai 1,0000, namun merosot tajam pada "
                "lipatan validasi ke *Mean CV AP* 0,5164 ± 0,0213 (*gap* +0,4836) dengan *Brier Score* 0,2359 yang bahkan lebih buruk "
                "daripada tebakan proporsi kelas `DummyClassifier`. Penerapan pemangkasan terisolasi melalui *Nested Cross-Validation* "
                "pada pohon tunggal (`DecisionTree Nested-CV`; parameter terpilih antar-lipatan berkisar pada `max_depth` 8 hingga "
                "`None` dengan `min_samples_leaf` 20 atau 40) memangkas *gap* pelatihan-validasi menjadi +0,0803 dan menaikkan *Mean "
                "CV AP* sebesar +0,2328 poin ke 0,7492 ± 0,0232 (*ROC-AUC* 0,8334 ± 0,0202; *Brier Score* 0,1414), tetapi tetap "
                "menempati peringkat terendah di antara seluruh model ter-tuning karena pembelahan ortogonal satu pohon tunggal "
                "terfragmentasi ketika menghadapi 213 kolom hasil *one-hot encoding*."
            ),
            (
                "Penggabungan ratusan pohon melalui *bagging* dan *boosting* memulihkan kelemahan pohon tunggal secara "
                "nyata. `RandomForest (default, n = 200)` mengangkat *Mean CV AP* ke 0,8075 ± 0,0085 meskipun masih menghafal data "
                "latih (*Mean Train AP* 1,0000; *gap* +0,1925), sedangkan `RandomForest (tuned Nested-CV)` memperbaiki *Mean CV AP* "
                "menjadi 0,8145 ± 0,0107 (*ROC-AUC* 0,8726 ± 0,0133; *F1-score* 0,6997; *Brier Score* 0,1237) dengan simpangan baku "
                "antar-lipatan paling kecil di antara seluruh kandidat. Ansambel sekuensial `GradientBoosting (tuned Nested-CV)` "
                "meraih angka *Mean CV AP* numerik tertinggi sebesar 0,8226 ± 0,0229 (*ROC-AUC* 0,8793 ± 0,0178; *F1-score* 0,7184 ± "
                "0,0294; *Brier Score* 0,1194 ± 0,0077). Namun, apabila diperiksa secara berpasangan per lipatan pada tabel 3 terhadap "
                "Regresi Logistik terregularisasi `LogisticRegression (C = 0,3)` yang mencatat *Mean CV AP* 0,8219 ± 0,0218 (*ROC-AUC* "
                "0,8792 ± 0,0156; *F1-score* 0,7137 ± 0,0191; *Brier Score* 0,1198 ± 0,0069), selisih rata-rata keduanya hanya "
                "+0,0008 ± 0,0133 poin *AP* (kurang dari seperlima belas simpangan baku antar-lipatan). Bahkan, `GradientBoosting "
                "(tuned Nested-CV)` hanya unggul pada 2 dari 5 lipatan dan justru memperoleh *AP* lebih rendah daripada "
                "`LogisticRegression (C = 0,3)` pada 3 lipatan lainnya, sementara `RandomForest (tuned Nested-CV)` dan "
                "`MLPClassifier ((32,) ReLU, ES)` (*Mean CV AP* 0,7939 ± 0,0127; *ROC-AUC* 0,8632 ± 0,0130; *Brier Score* 0,1303) "
                "masing-masing hanya melampaui Regresi Logistik pada 1 dari 5 lipatan."
            ),
            (
                "Ditinjau dari pertukaran kompleksitas, kalibrasi, dan waktu komputasi pada gambar 2(b) serta tabel 3, ketiadaan "
                "peningkatan kinerja yang konsisten dari model nonlinier menjadi faktor penentu pemilihan model. Pada pengukuran "
                "pelatihan tunggal berulang lima kali di perangkat uji yang sama, `LogisticRegression (C = 0,3)` memiliki median waktu "
                "*fit* 0,1374 detik dengan *gap Train-CV AP* paling terkendali (+0,0256, lebih rapat dibanding `C = 1,0` sebesar "
                "+0,0315). Sebaliknya, pelatihan tunggal konfigurasi terbaik `MLPClassifier` membutuhkan median 0,7777 detik (5,7 "
                "kali lebih lama), `RandomForest (tuned)` membutuhkan 3,2274 detik (23,5 kali lebih lama; *gap* +0,1404), dan "
                "`GradientBoosting (tuned)` membutuhkan 3,4140 detik (24,8 kali lebih lama; *gap* +0,0555), belum termasuk biaya "
                "pencarian *grid* bersarang yang mencapai rata-rata 30,98 detik per lipatan luar. Mengacu pada prinsip parsimoni "
                "ilmiah dan kebutuhan keterjelasan di lingkungan akademik [21], `LogisticRegression (C = 0,3)` ditetapkan sebagai "
                "model utama terpilih karena menyamai batas atas diskriminasi dan kalibrasi *Gradient Boosting* dengan kestabilan "
                "generalisasi lebih rapat, waktu fit sekitar seperdua puluh empat ansambel pohon, serta bobot *log-odds* aditif yang "
                "dapat diperiksa langsung per fitur."
            ),
        ],
        ("TBL2", "FIG2", "TBL3"),
    ),
    (
        "3.2. Evaluasi Satu Kali pada Test Set Terkunci Lintas Keluarga Model",
        [
            (
                "Setelah keputusan pemilihan model dan konfigurasi *hyperparameter* dari *Development Set* (`n = 3.539`) dikunci "
                "(untuk model berbasis pohon diperoleh dari *refit* `GridSearchCV` 5-lipatan di *Development Set*: `DecisionTree` "
                "`max_depth = None, min_samples_leaf = 40`; `RandomForest` `max_depth = None, max_features = 0,3, min_samples_leaf = 5`; "
                "dan `GradientBoosting` `n_estimators = 200, learning_rate = 0,1, max_depth = 2, min_samples_leaf = 15`), setiap "
                "perwakilan keluarga model dievaluasi satu kali pada *Test Set* terkunci (`n = 885`) sebagaimana dirangkum pada "
                "tabel 4 dan gambar 3."
            ),
            (
                "Hasil pada *Test Set* sejalan dengan kesimpulan validasi silang. Model terpilih `LogisticRegression (C = 0,3)` "
                "mencatat nilai tertinggi pada *Test AP* 0,8328 (melampaui *baseline* `DummyClassifier` 0,3209 sebesar +0,5119 poin), "
                "*ROC-AUC* 0,8938, *Recall* 0,6338, *F1-score* 0,7171, dan *Brier Score* terendah 0,1161, dengan *Precision* 0,8257, "
                "*Specificity* 0,9368, *Accuracy* 0,8395, dan *Balanced Accuracy* 0,7853; *Precision* (0,8500) dan *Specificity* "
                "(0,9501) tertinggi justru dicapai *MLP* yang lebih jarang memberi prediksi positif. Di urutan berikutnya, `MLPClassifier ((32,) ReLU, ES)` mencatat *Test AP* "
                "0,8237 (*ROC-AUC* 0,8890; *F1-score* 0,7025; *Brier Score* 0,1196) dan `GradientBoosting (tuned)` mencatat *Test AP* "
                "0,8212 (*ROC-AUC* 0,8883; *F1-score* 0,7012; *Brier Score* 0,1208), diikuti `RandomForest (tuned)` (*Test AP* 0,7926; "
                "*Brier Score* 0,1290) serta `DecisionTree (tuned)` (*Test AP* 0,7630; *Brier Score* 0,1365). Pada gambar 3(c), "
                "matriks kebingungan `LogisticRegression (C = 0,3)` pada ambang 0,50 menghasilkan `TP = 180`, `FP = 38`, `TN = 563`, "
                "dan `FN = 104`; perhitungan ulang manual seluruh rasio metrik dari keempat sel tersebut cocok terhadap keluaran "
                "`scikit-learn` hingga selisih absolut maksimum `1,11e-16`. Meskipun demikian, karena partisi *Test Set* (`n = 885`) "
                "pernah dievaluasi pada tahap eksplorasi linear terdahulu, keunggulan konsisten ini ditafsirkan secara hati-hati "
                "sebagai konfirmasi ketahanan model di dalam dataset institusi yang sama, bukan bukti generalisasi buta lintas kampus."
            ),
        ],
        ("TBL4", "FIG3"),
    ),
    (
        "3.3. Analisis Kesalahan Lintas Keluarga Model dan Mekanisme Penyensoran Enrolled",
        [
            (
                "Pemeriksaan struktur kesalahan klasifikasi pada tabel 4 dan empat studi kasus anonim pada tabel 5 mengungkap mengapa "
                "peningkatan kapasitas nonlinier melalui ansambel pohon maupun jaringan saraf gagal melampaui batas kinerja ~0,83 "
                "*AP* pada akhir Semester Pertama. Temuan paling menonjol adalah konsentrasi positif palsu (*False Positive*) pada "
                "mahasiswa berstatus *Enrolled*: pada `LogisticRegression (C = 0,3)`, sebanyak 25 dari total 38 positif palsu (65,79%) "
                "berasal dari 159 mahasiswa *Enrolled* (*False Positive Rate* 15,72%; selang kepercayaan Wilson 95% `[10,88%; 22,18%]`), "
                "sedangkan pada 442 mahasiswa *Graduate* hanya terjadi 13 positif palsu (*FPR* 2,94%; `[1,73%; 4,97%]`). Pola yang "
                "persis sama terulang di seluruh keluarga model lain: proporsi positif palsu yang berasal dari kelompok *Enrolled* "
                "mencapai 40 dari 54 kasus (74,07%) pada `DecisionTree`, 38 dari 49 kasus (77,55%) pada `RandomForest`, 35 dari 42 "
                "kasus (83,33%) pada `GradientBoosting`, dan 23 dari 30 kasus (76,67%) pada `MLPClassifier`."
            ),
            (
                "Tabel 5 memperlihatkan kesepakatan kegagalan lintas arsitektur pada tingkat individu. Pada kasus `#801` (negatif "
                "palsu berkeyakinan tinggi), mahasiswa pada akhirnya tercatat *Dropout*, tetapi selama Semester Pertama mengambil dan "
                "melulusi seluruh 8 mata kuliah dengan nilai rata-rata 12,83; akibatnya, kelima keluarga algoritma tanpa kecuali "
                "memberikan estimasi peluang risiko sangat rendah antara 0,0000 hingga 0,0694 (`Pred = 0`). Kasus tersebut menunjukkan "
                "bahwa sebagian putus studi tidak meninggalkan jejak pada fitur akhir Semester Pertama; penyebabnya tidak dapat "
                "ditelusuri dari data yang tersedia. Sebaliknya, pada kasus `#535` (mahasiswa *Enrolled* yang mengambil 6 mata kuliah namun lulus "
                "0 mata kuliah dengan nilai 0,00), kelima keluarga model secara serempak menandainya berisiko sangat tinggi dengan "
                "probabilitas 0,9168 hingga 0,9660 (`Pred = 1`); karena mahasiswa tersebut masih terdaftar aktif saat penutupan data, "
                "evaluasi biner menghukum prediksi tersebut sebagai positif palsu. Demikian pula pada kasus `#117` (mahasiswa "
                "*Graduate* yang gagal melulusi satu pun dari 5 mata kuliah di Semester Pertama), seluruh model memberikan skor risiko "
                "0,7273 hingga 0,9674 (`Pred = 1`), namun mahasiswa yang bersangkutan berhasil bangkit pada semester-semester "
                "berikutnya hingga lulus. Sementara itu, kasus perbatasan `#38` (mengambil 7 mata kuliah, lulus 6, nilai 11,67; aktual "
                "*Dropout*) menghasilkan probabilitas di sekitar ambang pemisah (`0,4999` pada Regresi Logistik, `0,4173` pada "
                "*Gradient Boosting*, `0,2589` pada *Random Forest*, `0,5185` pada *Decision Tree*, dan `0,7994` pada *MLP*), yang "
                "menunjukkan kerentanan keputusan biner kaku di zona ketidakpastian sekitar ambang 0,50."
            ),
        ],
        "TBL5",
    ),
    (
        "3.4. Audit Subkelompok Demografis dan Analisis Sensitivitas Tanpa Enrolled",
        [
            (
                "Untuk mencegah klaim keadilan model yang semu dari skor agregat [22], kinerja `LogisticRegression (C = 0,3)` pada "
                "*Test Set* (`n = 885`, ambang 0,50) diaudit lintas sebelas segmen demografis menggunakan selang kepercayaan Wilson "
                "95% sebagaimana dirinci pada tabel 6 dan gambar 4. Dua subkelompok teridentifikasi berstatus `INSUFFICIENT_EVIDENCE` "
                "karena penyebut kasus positifnya berada di bawah batas skrining operasional (`n_positive < 30`), yaitu penerima "
                "beasiswa (`n_total = 205`, namun hanya memuat `n_positive = 19` kasus *Dropout* atau prevalensi 9,27%, dengan "
                "*Recall* 0,3158 dan selang Wilson 95% sangat lebar `[0,1536; 0,5399]`) serta mahasiswa internasional (`n_total = 24`, "
                "`n_positive = 9`, *Recall* 0,4444 `[0,1888; 0,7333]`). Temuan ini menegaskan bahwa kecukupan ukuran kelompok total "
                "(`n = 205` pada penerima beasiswa) tidak menjamin kestabilan estimasi *Recall* apabila kejadian positif di dalamnya "
                "jarang. Pada subkelompok yang memenuhi batas skrining awal (`SCREENING_OK`), tampak variasi sensitivitas pada ambang "
                "seragam 0,50: mahasiswa berusia `<= 20` tahun (`n = 490`, `pos = 107`) mencatat *Recall* 0,5047 `[0,4114; 0,5976]` "
                "dan *FPR* 0,0392 `[0,0239; 0,0636]`, sedangkan kelompok usia `> 25` tahun (`n = 215`, `pos = 119`) mencatat *Recall* "
                "0,7395 `[0,6540; 0,8100]` disertai *FPR* lebih tinggi 0,1667 `[0,1053; 0,2537]`. Demikian pula mahasiswa laki-laki "
                "(`Recall` 0,7034 `[0,6246; 0,7718]`; *FPR* 0,0941 `[0,0587; 0,1474]`) memiliki distribusi skor risiko rata-rata lebih "
                "tinggi dibandingkan perempuan (`Recall` 0,5612 `[0,4781; 0,6409]`; *FPR* 0,0510 `[0,0340; 0,0760]`) sejalan dengan "
                "perbedaan prevalensi dasar *Dropout* kedua kelompok di data historis (46,03% berbanding 24,39%). Perbedaan tersebut "
                "merupakan sinyal risiko deskriptif akibat interaksi prevalensi dasar dengan satu ambang potong tunggal, bukan bukti "
                "diskriminasi kausal."
            ),
            (
                "Guna memeriksa seberapa besar ambiguitas kelas tersensor *Enrolled* memengaruhi evaluasi, tabel 7 merangkum analisis "
                "sensitivitas eksploratif menggunakan *Nested Cross-Validation* yang terisolasi penuh pada subset partisi terkunci "
                "tanpa mahasiswa *Enrolled* (*Dropout* lawan *Graduate*, `n_dev = 2.904`, `n_test = 726`, prevalensi *Dropout* "
                "39,15%). Ketika populasi dibatasi pada dua hasil akhir studi yang telah tuntas teramati, *Mean CV AP* meningkat "
                "serempak sekitar 0,09 hingga 0,13 poin di seluruh keluarga model: `GradientBoosting (tuned Nested-CV)` mencapai "
                "0,9173 ± 0,0129 (*Test eksploratif AP* 0,9191), `LogisticRegression (C = 0,3)` mencapai 0,9109 ± 0,0128 (*Test "
                "eksploratif AP* 0,9183), `RandomForest (tuned Nested-CV)` mencapai 0,9085 ± 0,0131 (*Test eksploratif AP* 0,9133), "
                "`MLPClassifier` mencapai 0,9039 ± 0,0131 (*Test eksploratif AP* 0,9076), dan `DecisionTree (tuned Nested-CV)` "
                "mencapai 0,8753 ± 0,0173 (*Test eksploratif AP* 0,8747). Kenaikan seragam di semua paradigma algoritma ini "
                "mengindikasikan bahwa definisi populasi target dan penyensoran kanan *Enrolled* sangat memengaruhi besaran metrik "
                "evaluasi, sekaligus memperlihatkan bahwa selisih antara Regresi Logistik dan *Gradient Boosting* tetap sangat tipis "
                "baik dengan maupun tanpa kelas *Enrolled*. Sesuai disiplin metodologi, hasil tabel 7 diposisikan murni sebagai "
                "analisis sensitivitas eksploratif terhadap perubahan definisi populasi dan bukan sebagai *blind test* baru maupun "
                "bukti hubungan sebab-akibat."
            ),
        ],
        ("TBL6", "FIG4", "TBL7"),
    ),
    (
        "3.5. Sintesis terhadap Penelitian Terdahulu, Implikasi, Keterbatasan, dan Etika",
        [
            (
                "Temuan penelitian ini memperjelas posisi empiris model linear di tengah literatur prediksi putus studi dan pembelajaran "
                "mesin data tabular. Sejalan dengan studi Kemper *et al.* [5] pada universitas di Jerman serta kajian pembatasan "
                "tahapan waktu Fernández-García *et al.* [6] dan Vaarma dan Li [10], indikator keberhasilan menyelesaikan mata kuliah "
                "pada semester pertama terbukti sudah membawa sinyal diskriminatif yang kuat (*ROC-AUC* ~0,88–0,89) tanpa memerlukan "
                "variabel semester kedua yang memicu *temporal leakage* [17]. Di sisi lain, hasil bahwa `MLPClassifier` tidak "
                "melampaui ansambel pohon maupun Regresi Logistik mendukung kesimpulan Shwartz-Ziv dan Armon [14], Grinsztajn *et al.* "
                "[15], serta Borisov *et al.* [16] mengenai keterbatasan jaringan saraf pada data tabular heterogen berukuran sedang. "
                "Kontribusi spesifik studi ini melampaui perbandingan akurasi standar pada dataset Realinho *et al.* [8] dengan "
                "menunjukkan bahwa setelah penyetelan *Nested Cross-Validation* yang bebas kebocoran [18] dan pengodean *one-hot* "
                "yang tepat, bahkan *Gradient Boosting* dan *Random Forest* tidak memberikan peningkatan bermakna atas Regresi "
                "Logistik berpenalti *L2*, sementara sebagian besar positif palsu di seluruh algoritma berasal dari fenomena struktural "
                "mahasiswa *Enrolled* yang tersensor kanan."
            ),
            (
                "Dari sisi keterbatasan metodologis dan ruang lingkup generalisasi, terdapat lima hal yang wajib diperhatikan. Pertama, "
                "partisi *Test Set* (`n = 885`) merupakan himpunan uji terkunci yang pernah dievaluasi pada tahap pengembangan linear "
                "sebelumnya, sehingga konfirmasi generalisasi yang benar-benar independen tetap membutuhkan kohort angkatan baru. "
                "Kedua, waktu komputasi yang dilaporkan spesifik terhadap perangkat keras dan lingkungan perangkat lunak pengujian "
                "(`AMD Ryzen 7 7435HS`, `scikit-learn 1.9.1`) sehingga rasio kecepatan tidak boleh digeneralisasi secara mutlak ke "
                "seluruh arsitektur komputasi. Ketiga, pada `Pipeline` `MLPClassifier` bawaan, pemisahan 10% validasi internal "
                "*early stopping* berlangsung sesudah transformasi skala dipelajari pada lipatan latih luar. Keempat, ambang keputusan "
                "0,50 digunakan sebagai titik pembanding standar lintas algoritma dan belum dioptimalkan terhadap kapasitas riil kuota "
                "konseling maupun variasi prevalensi antarsubkelompok. Kelima, karakteristik kurikuler, skema beasiswa, dan ekonomi "
                "makro pendidikan tinggi publik di Portugal tidak dapat diasumsikan berlaku langsung pada perguruan tinggi di "
                "Indonesia tanpa kalibrasi dan validasi ulang menggunakan data lokal."
            ),
            (
                "Implikasi praktis dan etika dari bukti empiris di atas menuntut pembatasan fungsi model secara tegas. Mengingat "
                "adanya mahasiswa yang gagal total pada Semester Pertama namun mampu bangkit hingga lulus (seperti kasus `#117`), "
                "mahasiswa berprestasi awal baik yang putus studi belakangan (kasus `#801`), serta lebarnya selang ketidakpastian "
                "pada subkelompok kecil seperti penerima beasiswa yang putus studi (`n_positive = 19`), model ini hanya layak "
                "digunakan sebagai prototipe pendukung keputusan (*human-in-the-loop*) bagi dosen pembimbing akademik atau unit "
                "konseling untuk menawarkan pendampingan belajar yang bersifat suportif dan sukarela [21], [22]. Skor risiko model "
                "dilarang digunakan secara otomatis untuk menjatuhkan sanksi akademik, mencabut hak beasiswa, menolak daftar ulang, "
                "atau memberikan pelabelan negatif permanen kepada mahasiswa. Sebagai pengungkapan integritas akademik, penyusunan "
                "kode modular, dokumentasi pengujian reproduksibilitas, dan perapian tata letak naskah dibantu oleh perangkat AI "
                "generatif (*Antigravity* untuk *refactoring* kode serta pengujian otomatis dan *ChatGPT* untuk peninjauan kritis "
                "metodologi), dengan seluruh eksekusi eksperimen, verifikasi angka, pemeriksaan sitasi primer, serta tanggung jawab "
                "ilmiah berada sepenuhnya pada penulis."
            ),
        ],
        None,
    ),
]


KESIMPULAN_PARAS = [
    (
        "Evaluasi komparatif bebas kebocoran waktu pada 28 fitur terbatas akhir Semester Pertama dataset pendidikan tinggi UCI ID "
        "697 (`N = 4.424`) menunjukkan bahwa peningkatan kompleksitas model nonlinier tidak menghasilkan keunggulan prediktif yang "
        "konsisten atas model linear terregularisasi. Pada validasi silang berstrata lima lipatan (`n = 3.539`), seluruh pembelajar "
        "melampaui *baseline* `DummyClassifier` (*Mean CV AP* 0,3213 ± 0,0007). Penyetelan *Nested Cross-Validation* memulihkan "
        "pohon keputusan tunggal dari *overfitting* berat (0,5164 ± 0,0213 menjadi 0,7492 ± 0,0232), sementara *Random Forest* "
        "mencapai 0,8145 ± 0,0107, *MLP* satu lapisan tersembunyi mencapai 0,7939 ± 0,0127, dan *Gradient Boosting* mencapai "
        "0,8226 ± 0,0229 yang praktis setara dengan Regresi Logistik berpenalti *L2* (`C = 0,3`) sebesar 0,8219 ± 0,0218 (selisih "
        "berpasangan +0,0008 ± 0,0133; *Brier Score* 0,1198 ± 0,0069) namun dengan waktu pelatihan tunggal 24,8 kali lebih lama. "
        "Pada evaluasi akhir satu kali di *Test Set* terkunci (`n = 885`), `LogisticRegression (C = 0,3)` mencatat *AP* tertinggi "
        "lintas keluarga algoritma dengan *Test AP* 0,8328, *ROC-AUC* 0,8938, *F1-score* 0,7171, dan *Brier Score* 0,1161 "
        "(`TP = 180`, `FP = 38`, `TN = 563`, `FN = 104`)."
    ),
    (
        "Analisis kesalahan lintas keluarga model menunjukkan bahwa antara 65,79% hingga 83,33% positif palsu di seluruh algoritma "
        "berasal dari mahasiswa berstatus *Enrolled* yang mengalami penyensoran kanan, sedangkan eksklusi eksploratif kelas "
        "*Enrolled* menaikkan *Mean CV AP* seluruh keluarga model utama ke kisaran 0,9039 hingga 0,9173. Audit subkelompok dengan "
        "selang kepercayaan Wilson 95% juga menunjukkan ketidakcukupan bukti statistik pada kelompok positif kecil (seperti penerima "
        "beasiswa yang putus studi) serta variasi sensitivitas antarkelompok usia pada ambang tunggal 0,50, di samping keterbatasan "
        "pemakaian ulang partisi *Test Set* historis dan konteks institusi Portugal. Oleh sebab itu, Regresi Logistik terregularisasi "
        "direkomendasikan hanya sebagai instrumen skrining awal pendampingan akademik suportif dengan peninjauan manusia. Penelitian "
        "selanjutnya disarankan menerapkan analisis kesintasan (*survival analysis*) atau pelacakan kohort longitudinal untuk "
        "memodelkan mahasiswa tersensor *Enrolled* secara tepat, menguji penyesuaian ambang keputusan berbasis kuota layanan "
        "bimbingan, serta melaksanakan validasi eksternal prospektif pada data perguruan tinggi di Indonesia."
    ),
]


REFERENCES_IEEE = [
    "[1]\tE. Alyahyan and D. Düştegör, “Predicting academic success in higher education: literature review and best practices,” *Int. J. Educ. Technol. High. Educ.*, vol. 17, no. 1, art. no. 3, pp. 1–21, 2020, doi: 10.1186/s41239-020-0177-7.",
    "[2]\tA. Behr, M. Giese, H. D. Teguim K., and K. Theune, “Early prediction of university dropouts – A random forest approach,” *Jahrb. Natl. Okon. Stat.*, vol. 240, no. 6, pp. 743–789, 2020, doi: 10.1515/jbnst-2019-0006.",
    "[3]\tD. Bañeres, M. E. Rodríguez, A. E. Guerrero-Roldán, and A. Karadeniz, “An early warning system to detect at-risk students in online higher education,” *Appl. Sci.*, vol. 10, no. 13, art. no. 4427, 2020, doi: 10.3390/app10134427.",
    "[4]\tJ. Berens, K. Schneider, S. Görtz, S. Oster, and J. Burghoff, “Early detection of students at risk – Predicting student dropouts using administrative student data from German universities and machine learning methods,” *J. Educ. Data Min.*, vol. 11, no. 3, pp. 1–41, 2019, doi: 10.5281/zenodo.3594771.",
    "[5]\tL. Kemper, G. Vorhoff, and B. U. Wigger, “Predicting student dropout: A machine learning approach,” *Eur. J. High. Educ.*, vol. 10, no. 1, pp. 28–47, 2020, doi: 10.1080/21568235.2020.1718520.",
    "[6]\tA. J. Fernández-García, J. C. Preciado, F. J. Melchor, R. Rodríguez-Echeverría, J. M. Conejero, and F. Sánchez-Figueroa, “A real-life machine learning experience for predicting university dropout at different stages using academic data,” *IEEE Access*, vol. 9, pp. 133076–133090, 2021, doi: 10.1109/ACCESS.2021.3115851.",
    "[7]\tM. V. Martins, D. Tolledo, J. Machado, L. M. T. Baptista, and V. Realinho, “Early prediction of student’s performance in higher education: A case study,” in *Trends and Applications in Information Systems and Technologies (WorldCIST 2021)*, Adv. Intell. Syst. Comput., vol. 1365, Cham, Switzerland: Springer, 2021, pp. 166–175, doi: 10.1007/978-3-030-72657-7_16.",
    "[8]\tV. Realinho, J. Machado, L. Baptista, and M. V. Martins, “Predicting student dropout and academic success,” *Data*, vol. 7, no. 11, art. no. 146, 2022, doi: 10.3390/data7110146.",
    "[9]\tV. Christou *et al.*, “Performance and early drop prediction for higher education students using machine learning,” *Expert Syst. Appl.*, vol. 225, art. no. 120079, 2023, doi: 10.1016/j.eswa.2023.120079.",
    "[10]\tM. Vaarma and H. Li, “Predicting student dropouts with machine learning: An empirical study in Finnish higher education,” *Technol. Soc.*, vol. 76, art. no. 102474, 2024, doi: 10.1016/j.techsoc.2024.102474.",
    "[11]\tT.-T. Huynh-Cam, L.-S. Chen, and T.-C. Lu, “Early prediction models and crucial factor extraction for first-year undergraduate student dropouts,” *J. Appl. Res. High. Educ.*, vol. 17, no. 2, pp. 624–639, 2024, doi: 10.1108/JARHE-10-2023-0461.",
    "[12]\tL. Breiman, “Random forests,” *Mach. Learn.*, vol. 45, no. 1, pp. 5–32, 2001, doi: 10.1023/A:1010933404324.",
    "[13]\tJ. H. Friedman, “Greedy function approximation: A gradient boosting machine,” *Ann. Stat.*, vol. 29, no. 5, pp. 1189–1232, 2001, doi: 10.1214/aos/1013203451.",
    "[14]\tR. Shwartz-Ziv and A. Armon, “Tabular data: Deep learning is not all you need,” *Inf. Fusion*, vol. 81, pp. 84–90, 2022, doi: 10.1016/j.inffus.2021.11.011.",
    "[15]\tL. Grinsztajn, E. Oyallon, and G. Varoquaux, “Why do tree-based models still outperform deep learning on typical tabular data?,” in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, vol. 35, 2022, pp. 507–520, doi: 10.52202/068431-0037.",
    "[16]\tV. Borisov, T. Leemann, K. Seßler, J. Haug, M. Pawelczyk, and G. Kasneci, “Deep neural networks and tabular data: A survey,” *IEEE Trans. Neural Netw. Learn. Syst.*, vol. 35, no. 6, pp. 7499–7519, 2024, doi: 10.1109/TNNLS.2022.3229161.",
    "[17]\tS. Kapoor and A. Narayanan, “Leakage and the reproducibility crisis in machine-learning-based science,” *Patterns*, vol. 4, no. 9, art. no. 100804, 2023, doi: 10.1016/j.patter.2023.100804.",
    "[18]\tA. Vabalas, E. Gowen, E. Poliakoff, and A. J. Casson, “Machine learning algorithm validation with a limited sample size,” *PLOS ONE*, vol. 14, no. 11, art. no. e0224365, 2019, doi: 10.1371/journal.pone.0224365.",
    "[19]\tT. Saito and M. Rehmsmeier, “The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets,” *PLOS ONE*, vol. 10, no. 3, art. no. e0118432, 2015, doi: 10.1371/journal.pone.0118432.",
    "[20]\tT. Silva Filho, H. Song, M. Perello-Nieto, R. Santos-Rodríguez, M. Kull, and P. Flach, “Classifier calibration: A survey on how to assess and improve predicted class probabilities,” *Mach. Learn.*, vol. 112, no. 9, pp. 3211–3260, 2023, doi: 10.1007/s10994-023-06336-7.",
    "[21]\tH. Khosravi *et al.*, “Explainable artificial intelligence in education,” *Comput. Educ.: Artif. Intell.*, vol. 3, art. no. 100074, 2022, doi: 10.1016/j.caeai.2022.100074.",
    "[22]\tR. S. Baker and A. Hawn, “Algorithmic bias in education,” *Int. J. Artif. Intell. Educ.*, vol. 32, no. 4, pp. 1052–1092, 2022, doi: 10.1007/s40593-021-00285-9.",
    "[23]\tV. Realinho, M. Vieira Martins, J. Machado, and L. Baptista, “Predict Students’ Dropout and Academic Success,” UCI Machine Learning Repository, Dataset ID 697, 2021, doi: 10.24432/C5MC89.",
    "[24]\tF. Pedregosa *et al.*, “Scikit-learn: Machine learning in Python,” *J. Mach. Learn. Res.*, vol. 12, pp. 2825–2830, 2011. [Online]. Available: https://jmlr.org/papers/v12/pedregosa11a.html",
    "[25]\tL. D. Brown, T. T. Cai, and A. DasGupta, “Interval estimation for a binomial proportion,” *Stat. Sci.*, vol. 16, no. 2, pp. 101–133, 2001, doi: 10.1214/ss/1009213286.",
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
            ["Kategorikal nominal tak berurutan", "9", "Marital status, Application mode, Course, Previous qualification, Nacionality, Mother's/Father's qualification & occupation", "Dipakai", "SimpleImputer(most_frequent) + OneHotEncoder(ignore) (194 kolom Dev)"],
            ["Akademik Semester 2", "6", "Curricular units 2nd sem (credited, enrolled, evaluations, approved, grade, without evaluations)", "Dikeluarkan", "Mencegah temporal leakage (belum tersedia di akhir Sem. 1)"],
            ["Administratif pembayaran", "2", "Debtor, Tuition fees up to date", "Dikeluarkan", "Eksklusi konservatif (periode pembaruan status tidak bertanggal)"],
            ["Target status studi", "1", "Target (Graduate = 2.209; Dropout = 1.421; Enrolled = 794)", "Target", "Dipetakan biner: Dropout = 1 (32,12%), lainnya = 0 (67,88%)"],
        ],
        "footnote": "a Total 28 fitur terpilih menghasilkan 213 kolom matriks fitur pada Development Set (n = 3.539) di dalam ColumnTransformer.",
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
        "footnote": "a Model utama terpilih berdasarkan keseimbangan Mean CV AP, kalibrasi Brier Score, celah Train-CV terendah, efisiensi waktu, dan keterjelasan log-odds. Simpangan baku dihitung antar-5 lipatan (ddof = 1).",
    },
    "TBL3": {
        "num": "Tabel 3.",
        "caption": "Selisih berpasangan per lipatan terhadap LogisticRegression (C = 0,3) dan benchmark waktu pelatihan tunggal berulang (5 pengulangan).",
        "headers": ["Perwakilan Model", "Selisih Mean CV AP ± SD", "Rentang Selisih Lipatan", "Lipatan Unggul / Kalah", "Median Fit Tunggal (dtk)", "Median Prediksi (dtk)"],
        "widths_mm": [41, 29, 28, 22, 20, 19],
        "aligns": ["left", "right", "center", "center", "right", "right"],
        "rows": [
            ["LogisticRegression (C = 0,3) [Acuan]", "0,0000 ± 0,0000", "[0,0000; 0,0000]", "—", "0,1374", "0,0199"],
            ["LogisticRegression (C = 1,0)", "+0,0002 ± 0,0022", "[-0,0024; +0,0025]", "2 / 3", "0,1884", "0,0162"],
            ["DecisionTree (Nested-CV / refit)", "-0,0727 ± 0,0268", "[-0,1023; -0,0343]", "0 / 5", "0,1168", "0,0167"],
            ["RandomForest (Nested-CV / refit)", "-0,0074 ± 0,0237", "[-0,0222; +0,0348]", "1 / 4", "3,2274", "0,0647"],
            ["GradientBoosting (Nested-CV / refit)", "+0,0008 ± 0,0133", "[-0,0164; +0,0142]", "2 / 3", "3,4140", "0,0168"],
            ["MLPClassifier ((32,) ReLU, ES)", "-0,0280 ± 0,0207", "[-0,0568; +0,0008]", "1 / 4", "0,7777", "0,0148"],
        ],
        "footnote": "a Pengukuran single-fit (n_jobs = 1) dijalankan 5 kali pada Development Set (n = 3.539) dan prediksi pada Test Set (n = 885) menggunakan AMD Ryzen 7 7435HS (Python 3.14.5, scikit-learn 1.9.1).",
    },
    "TBL4": {
        "num": "Tabel 4.",
        "caption": "Hasil evaluasi akhir satu kali pada Test Set terkunci (n = 885; 284 Dropout; ambang 0,50) lintas keluarga model beserta asal positif palsu.",
        "headers": ["Model Terkunci (Fit pada Dev)", "Test AP", "ROC-AUC", "Precision", "Recall", "Specificity", "F1", "Brier", "TP / FP / TN / FN", "FP Enrolled"],
        "widths_mm": [34, 11, 13, 13, 11, 15, 11, 11, 24, 16],
        "aligns": ["left", "right", "right", "right", "right", "right", "right", "right", "center", "center"],
        "rows": [
            ["DummyClassifier (prior)", "0,3209", "0,5000", "0,0000", "0,0000", "1,0000", "0,0000", "0,2179", "0 / 0 / 601 / 284", "0 / 0"],
            ["LogisticRegression (C = 0,3)a", "0,8328", "0,8938", "0,8257", "0,6338", "0,9368", "0,7171", "0,1161", "180 / 38 / 563 / 104", "25 / 38 (65,8%)"],
            ["DecisionTree (tuned, refit Dev)", "0,7630", "0,8401", "0,7568", "0,5915", "0,9101", "0,6640", "0,1365", "168 / 54 / 547 / 116", "40 / 54 (74,1%)"],
            ["RandomForest (tuned, refit Dev)", "0,7926", "0,8708", "0,7813", "0,6162", "0,9185", "0,6890", "0,1290", "175 / 49 / 552 / 109", "38 / 49 (77,6%)"],
            ["GradientBoosting (tuned, refit Dev)", "0,8212", "0,8883", "0,8073", "0,6197", "0,9301", "0,7012", "0,1208", "176 / 42 / 559 / 108", "35 / 42 (83,3%)"],
            ["MLPClassifier ((32,) ReLU, ES)", "0,8237", "0,8890", "0,8500", "0,5986", "0,9501", "0,7025", "0,1196", "170 / 30 / 571 / 114", "23 / 30 (76,7%)"],
        ],
        "footnote": "a Partisi Test Set (n = 885) memiliki riwayat evaluasi pada tahap pengembangan linear sebelumnya sehingga tidak diklaim sebagai blind test kohort baru. Kolom FP Enrolled menunjukkan proporsi positif palsu yang berstatus asli Enrolled.",
    },
    "TBL5": {
        "num": "Tabel 5.",
        "caption": "Perbandingan probabilitas prediksi P(Dropout) lintas lima keluarga model pada empat kasus kesalahan representatif di Test Set.",
        "headers": ["Indeks & Profil Kasus (Sem. 1)", "Status Asli (Label)", "LogReg (C=0,3)", "Decision Tree", "Random Forest", "Gradient Boosting", "MLP ((32,))", "Diagnosis Sumber Masalah"],
        "widths_mm": [35, 20, 14, 14, 14, 15, 14, 33],
        "aligns": ["left", "center", "right", "right", "right", "right", "right", "left"],
        "rows": [
            ["#801: Ambil 8, Lulus 8, Nilai 12,83", "Dropout (1)", "0,0232 (0)", "0,0000 (0)", "0,0694 (0)", "0,0588 (0)", "0,0298 (0)", "FN serempak: putus studi pasca-Sem. 1 tanpa sinyal akademik awal"],
            ["#535: Ambil 6, Lulus 0, Nilai 0,00", "Enrolled (0)", "0,9495 (1)", "0,9500 (1)", "0,9642 (1)", "0,9168 (1)", "0,9660 (1)", "FP serempak: penyensoran kanan pada mahasiswa aktif berprestasi 0"],
            ["#117: Ambil 5, Lulus 0, Nilai 0,00", "Graduate (0)", "0,9403 (1)", "0,7273 (1)", "0,8491 (1)", "0,8038 (1)", "0,9674 (1)", "FP serempak: kegagalan awal Sem. 1 yang berhasil pulih hingga lulus"],
            ["#38: Ambil 7, Lulus 6, Nilai 11,67", "Dropout (1)", "0,4999 (0)", "0,5185 (1)", "0,2589 (0)", "0,4173 (0)", "0,7994 (1)", "Kasus perbatasan: sensitivitas ambang potong biner di sekitar 0,50"],
        ],
        "footnote": "a Angka di dalam tanda kurung setelah probabilitas menyatakan keputusan prediksi biner (0 atau 1) pada ambang tetap 0,50.",
    },
    "TBL6": {
        "num": "Tabel 6.",
        "caption": "Audit performa subkelompok LogisticRegression (C = 0,3) pada Test Set (n = 885; ambang 0,50) beserta selang kepercayaan Wilson 95%.",
        "headers": ["Subkelompok", "n (Pos / Neg)", "TP / FP / TN / FN", "Recall [Wilson 95% CI]", "FPR [Wilson 95% CI]", "F1", "Status Bukti"],
        "widths_mm": [27, 20, 22, 26, 26, 11, 27],
        "aligns": ["left", "center", "center", "center", "center", "right", "center"],
        "rows": [
            ["Gender: Perempuan", "570 (139 / 431)", "78 / 22 / 409 / 61", "0,5612 [0,4781; 0,6409]", "0,0510 [0,0340; 0,0760]", "0,6527", "SCREENING_OK"],
            ["Gender: Laki-laki", "315 (145 / 170)", "102 / 16 / 154 / 43", "0,7034 [0,6246; 0,7718]", "0,0941 [0,0587; 0,1474]", "0,7757", "SCREENING_OK"],
            ["Beasiswa: Tidak (0)", "680 (265 / 415)", "174 / 35 / 380 / 91", "0,6566 [0,5975; 0,7112]", "0,0843 [0,0613; 0,1150]", "0,7342", "SCREENING_OK"],
            ["Beasiswa: Ya (1)", "205 (19 / 186)", "6 / 3 / 183 / 13", "0,3158 [0,1536; 0,5399]", "0,0161 [0,0055; 0,0463]", "0,4286", "INSUFFICIENTa"],
            ["Usia: <= 20 tahun", "490 (107 / 383)", "54 / 15 / 368 / 53", "0,5047 [0,4114; 0,5976]", "0,0392 [0,0239; 0,0636]", "0,6136", "SCREENING_OK"],
            ["Usia: 21–25 tahun", "180 (58 / 122)", "38 / 7 / 115 / 20", "0,6552 [0,5267; 0,7644]", "0,0574 [0,0281; 0,1137]", "0,7379", "SCREENING_OK"],
            ["Usia: > 25 tahun", "215 (119 / 96)", "88 / 16 / 80 / 31", "0,7395 [0,6540; 0,8100]", "0,1667 [0,1053; 0,2537]", "0,7892", "SCREENING_OK"],
            ["Pindahan: Tidak (0)", "401 (149 / 252)", "103 / 19 / 233 / 46", "0,6913 [0,6131; 0,7599]", "0,0754 [0,0488; 0,1147]", "0,7601", "SCREENING_OK"],
            ["Pindahan: Ya (1)", "484 (135 / 349)", "77 / 19 / 330 / 58", "0,5704 [0,4860; 0,6508]", "0,0544 [0,0351; 0,0834]", "0,6667", "SCREENING_OK"],
            ["Internasional: Tidak (0)", "861 (275 / 586)", "176 / 38 / 548 / 99", "0,6400 [0,5817; 0,6944]", "0,0648 [0,0476; 0,0877]", "0,7198", "SCREENING_OK"],
            ["Internasional: Ya (1)", "24 (9 / 15)", "4 / 0 / 15 / 5", "0,4444 [0,1888; 0,7333]", "0,0000 [0,0000; 0,2039]", "0,6154", "INSUFFICIENTa"],
            ["Kelas Asli: Graduate", "442 (0 / 442)", "0 / 13 / 429 / 0", "NA (kelas negatif)", "0,0294 [0,0173; 0,0497]", "NA", "SINGLE_CLASS"],
            ["Kelas Asli: Enrolled", "159 (0 / 159)", "0 / 25 / 134 / 0", "NA (kelas negatif)", "0,1572 [0,1088; 0,2218]", "NA", "SINGLE_CLASS"],
        ],
        "footnote": "a INSUFFICIENT = INSUFFICIENT_EVIDENCE karena n_total < 50 atau n_positive < 30; SCREENING_OK menyatakan batas penyaringan operasional proyek dan bukan jaminan presisi statistik mutlak.",
    },
    "TBL7": {
        "num": "Tabel 7.",
        "caption": "Hasil analisis sensitivitas eksploratif Nested Cross-Validation tanpa kelas Enrolled (Dropout lawan Graduate; n_dev = 2.904, n_test = 726).",
        "headers": ["Konfigurasi Model (Tanpa Enrolled)", "Mean Train AP", "Mean CV AP ± SD", "Mean CV ROC-AUC ± SD", "Mean CV F1", "Mean CV Brier", "Test AP Eksploratif"],
        "widths_mm": [43, 16, 24, 25, 15, 16, 20],
        "aligns": ["left", "right", "right", "right", "right", "right", "right"],
        "rows": [
            ["DummyClassifier (prior)", "0,3915", "0,3915 ± 0,0009", "0,5000 ± 0,0000", "0,0000", "0,2382", "0,3912"],
            ["LogisticRegression (C = 0,3)", "0,9274", "0,9109 ± 0,0128", "0,9191 ± 0,0098", "0,8189", "0,0993", "0,9183"],
            ["DecisionTree (tuned Nested-CV)", "0,9110", "0,8753 ± 0,0173", "0,8879 ± 0,0112", "0,7988", "0,1160", "0,8747"],
            ["RandomForest (tuned Nested-CV)", "0,9913", "0,9085 ± 0,0131", "0,9158 ± 0,0120", "0,8177", "0,1020", "0,9133"],
            ["GradientBoosting (tuned Nested-CV)", "0,9550", "0,9173 ± 0,0129", "0,9227 ± 0,0123", "0,8240", "0,0957", "0,9191"],
            ["MLPClassifier ((32,) ReLU, ES)", "0,9409", "0,9039 ± 0,0131", "0,9136 ± 0,0084", "0,8089", "0,1045", "0,9076"],
        ],
        "footnote": "a Seluruh pemilihan hyperparameter pohon dilakukan ulang dengan Nested CV murni pada subset Development tanpa Enrolled (n = 2.904). Evaluasi ini bersifat eksploratif terhadap perubahan populasi target dan bukan blind test baru.",
    },
}


FIGURES_SPEC = {
    "FIG1": {
        "file": "fig01_distribusi_target_dan_fitur_s1.png",
        "num": "Gambar 1.",
        "caption": "Profil dataset UCI ID 697 (N = 4.424): (a) distribusi tiga kelas asli dan pemetaan target biner; (b) sebaran jumlah mata kuliah lulus Semester Pertama per kelas asli (*Enrolled masih aktif saat penutupan data).",
        "width_mm": 145,
    },
    "FIG2": {
        "file": "fig02_perbandingan_cv_10_model.png",
        "num": "Gambar 2.",
        "caption": "Perbandingan validasi silang lima lipatan pada Development Set (n = 3.539): (a) Mean CV Average Precision (±1 SD) terhadap Mean Train AP; (b) pertukaran Mean CV Brier Score terhadap median waktu pelatihan tunggal (*model utama terpilih).",
        "width_mm": 150,
    },
    "FIG3": {
        "file": "fig03_evaluasi_test_lintas_keluarga.png",
        "num": "Gambar 3.",
        "caption": "Evaluasi akhir satu kali pada Test Set terkunci (n = 885): (a) kurva Precision-Recall lintas keluarga model; (b) kurva ROC lintas keluarga model; (c) matriks kebingungan LogisticRegression (C = 0,3) pada ambang 0,50.",
        "width_mm": 150,
    },
    "FIG4": {
        "file": "fig04_audit_subkelompok_wilson_ci.png",
        "num": "Gambar 4.",
        "caption": "Profil audit subkelompok demografis LogisticRegression (C = 0,3) pada Test Set (n = 885; ambang 0,50) beserta selang kepercayaan Wilson 95%: (a) Recall; (b) False Positive Rate (* = INSUFFICIENT_EVIDENCE).",
        "width_mm": 150,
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
    ]
    lower_prose = full_prose.lower()
    for bp in banned_phrases:
        assert bp not in lower_prose, f"Banned cliché/calque phrase found: {bp!r}"

    # Verify IEEE citations [1]..[25] appear in strict ascending order of first appearance!
    body_only = "\n".join([*PENDAHULUAN_PARAS, *(p for _, pl, _ in METODE_SECTIONS + HASIL_SECTIONS for p in pl if p not in EQUATIONS_SPEC), *KESIMPULAN_PARAS])
    seen_order = []
    for m in re.finditer(r"\[(\d+)\]", body_only):
        num = int(m.group(1))
        if num not in seen_order:
            seen_order.append(num)
    expected_order = list(range(1, 26))
    assert seen_order == expected_order, f"Citation first-appearance order mismatch!\nExpected: {expected_order}\nActual  : {seen_order}"
    print(f"Citation order check  : PASS (strict [1]..[25] ascending order, 0 missing, 0 orphan)")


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
        set_cell_margins(cell, top_dxa=48, bottom_dxa=48, left_dxa=38, right_dxa=38)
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
            set_cell_margins(cell, top_dxa=36, bottom_dxa=36, left_dxa=38, right_dxa=38)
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

    # 1. Title: 17 pt Times New Roman Bold, left-aligned, space_before ~20mm, space_after ~7mm so 1. Pendahuluan starts on Page 1 per P009/P011
    p_title = doc.add_paragraph()
    format_para(p_title, align=WD_ALIGN_PARAGRAPH.LEFT, before_pt=56.0, after_pt=18.0, line_spacing=1.12, keep_with_next=True)
    add_formatted_runs(p_title, TITLE, size_pt=17.0, base_bold=True)

    # 2. Author: indented 25 mm, 11 pt Times New Roman Bold, F Hifziansyah*1 (P002, P058)
    p_auth = doc.add_paragraph()
    format_para(p_auth, align=WD_ALIGN_PARAGRAPH.LEFT, left_mm=25.0, before_pt=0.0, after_pt=3.0, keep_with_next=True)
    add_formatted_runs(p_auth, AUTHOR_LINE_KONSTELASI, size_pt=11.0, base_bold=True)
    r_sup = p_auth.add_run("*1")
    r_sup.font.name = "Times New Roman"
    r_sup.font.size = Pt(11.0)
    r_sup.bold = True
    r_sup.font.superscript = True

    # 3. Affiliation: indented 25 mm, 11 pt Times New Roman (P003, P060)
    p_aff = doc.add_paragraph()
    format_para(p_aff, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left_mm=25.0, before_pt=0.0, after_pt=3.0, keep_with_next=True)
    r_a1 = p_aff.add_run("1")
    r_a1.font.name = "Times New Roman"
    r_a1.font.size = Pt(11.0)
    r_a1.font.superscript = True
    add_formatted_runs(p_aff, AFFILIATION_TEXT, size_pt=11.0)

    # 4. E-mail: indented 25 mm, 11 pt Times New Roman (P007)
    p_em = doc.add_paragraph()
    format_para(p_em, align=WD_ALIGN_PARAGRAPH.LEFT, left_mm=25.0, before_pt=0.0, after_pt=8.0, keep_with_next=True)
    add_formatted_runs(p_em, f"E-mail: {EMAIL_TEXT}", size_pt=11.0)
    r_em_sup = p_em.add_run("*1")
    r_em_sup.font.name = "Times New Roman"
    r_em_sup.font.size = Pt(11.0)
    r_em_sup.font.superscript = True

    # 5. Abstrak (ID) & Kata kunci: 10 pt Times New Roman, indented 25 mm (P009, P010)
    p_ab_id = doc.add_paragraph()
    format_para(p_ab_id, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left_mm=25.0, before_pt=0.0, after_pt=4.0, line_spacing=1.0)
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

    # 6. Abstract (EN) & Keywords: 10 pt Times New Roman Italic, indented 25 mm, ~10 mm space after (P011, P012)
    p_ab_en = doc.add_paragraph()
    format_para(p_ab_en, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left_mm=25.0, before_pt=0.0, after_pt=4.0, line_spacing=1.0)
    r_abe_lbl = p_ab_en.add_run("Abstract. ")
    r_abe_lbl.font.name = "Times New Roman"
    r_abe_lbl.font.size = Pt(10.0)
    r_abe_lbl.bold = True
    r_abe_lbl.italic = True
    add_formatted_runs(p_ab_en, ABSTRACT_EN.replace("*", ""), size_pt=10.0, base_italic=True)

    p_kw_en = doc.add_paragraph()
    format_para(p_kw_en, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left_mm=25.0, before_pt=0.0, after_pt=20.0, line_spacing=1.0)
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

    # Section 1: Pendahuluan (no subheadings per P023; 10 mm space already after Keywords)
    add_section_heading("1. Pendahuluan", before_pt=0.0)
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
            after_pt=2.5,
            line_spacing=1.0,
        )
        pr.paragraph_format.tab_stops.add_tab_stop(Mm(9.0), WD_TAB_ALIGNMENT.LEFT)
        add_formatted_runs(pr, ref_line, size_pt=10.0)

    doc.save(str(DOCX_OUT))
    clean_unused_media_in_docx(DOCX_OUT)
    print(f"Built Word manuscript on KONSTELASI template: {DOCX_OUT} ({DOCX_OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    verify_text_constraints()
    build_markdown()
    build_docx()
