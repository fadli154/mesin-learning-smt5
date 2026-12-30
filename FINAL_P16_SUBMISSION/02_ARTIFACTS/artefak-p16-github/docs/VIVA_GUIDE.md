# Panduan Viva Individual Pertemuan 16 (5–7 Menit)

Pegangan presentasi lisan, demonstrasi langsung kode/artefak, dan tanya jawab teknis berdurasi 5–7 menit untuk **Fadli Hifziansyah (NIM 241730042)**. Seluruh nama berkas, fungsi, dan angka diverifikasi terhadap repositori `artefak-p16-github/`.

## 1. Alur Waktu Viva (Total 6 Menit 30 Detik)

| Segmen | Waktu | Durasi | Poin Utama | Bukti Langsung yang Ditunjukkan |
|---|---|---|---|---|
| 1. Masalah & Data | `0:00 – 0:45` | 45 dtk | Prediksi dini risiko *dropout* akhir Semester Pertama untuk membantu dosen wali memprioritaskan bimbingan sukarela (bukan sanksi otomatis). UCI `#697` (`N = 4.424`, `32,12%` *Dropout*, 0 *missing*, 0 duplikasi). | `docs/DATA_CARD.md`, `reports/figures/article_fig01.png` |
| 2. Konfigurasi, Split & Anti-Leakage | `0:45 – 1:55` | 70 dtk | Konfigurasi terpusat di `configs/default.yaml` (`load_config()`). Pencegahan leakage dua lapis: (a) 6 fitur Sem 2 + 2 kolom pembayaran tanpa cap waktu dibuang; (b) `SimpleImputer`, `StandardScaler`, `OneHotEncoder` dibungkus dalam `Pipeline` (`build_preprocessor()`). Jujur menyebut `n = 885` sebagai *historical held-out* (pernah diakses P11–P12), bukan *blind test*. | `configs/default.yaml`, `src/student_dropout_ml/data.py::create_locked_split`, `src/student_dropout_ml/preprocessing.py::build_preprocessor`, `docs/DATA_LEAKAGE_AUDIT.md` |
| 3. Metrik & Baseline | `1:55 – 2:55` | 60 dtk | Kelas timpang (`32,12%` positif) sehingga **Average Precision (AP)** jadi metrik primer. Baseline `DummyClassifier (prior)` meraih CV AP `0,3213 ± 0,0007`; seluruh model pembelajar naik jauh ke `0,7492–0,8226`. | `reports/tables/baseline_comparison.csv`, `reports/figures/article_fig02.png` |
| 4. Perbandingan & Pemilihan Model | `2:55 – 4:10` | 75 dtk | `GradientBoosting (Nested-CV)` `0,8226 ± 0,0229` vs `LogisticRegression (C=0,3)` `0,8219 ± 0,0218` (selisih `0,0008`, `LogReg` unggul `3/5` fold, gap *Train–CV* terkecil `+0,0256`, kalibrasi *slope* `0,9817`, interpretabel, jauh lebih cepat dilatih). Jujur menyebut anggaran pencarian *Nested-CV* tidak sama (`6, 24, 18, 24, 8`). | `src/student_dropout_ml/evaluation.py::evaluate_models_cv`, `reports/tables/cv_model_comparison.csv`, `reports/figures/article_fig05.png` |
| 5. Error, Bias & Sensitivitas | `4:10 – 5:15` | 65 dtk | `65,79%` (`25/38`) FP `LogReg` berasal dari `Enrolled` (*right-censoring*). Kasus `#801` (lulus 8/8 MK Sem 1 tapi *dropout*) luput di semua 5 keluarga model. Audit Wilson 95% CI menunjukkan Recall Perempuan (`55,4%`) < Laki-laki (`71,0%`); penerima beasiswa (`n_pos=19`) & internasional (`n_pos=9`) berstatus `INSUFFICIENT_EVIDENCE`. | `reports/tables/error_analysis.csv`, `reports/tables/subgroup_evaluation.csv`, `reports/figures/article_fig03.png`, `reports/figures/article_fig04.png` |
| 6. Batas, Monitoring & Status | `5:15 – 6:30` | 75 dtk | Larangan penggunaan untuk DO otomatis/beasiswa/stigma; belum siap dipasang langsung di kampus Indonesia tanpa validasi *out-of-time* lokal; rencana monitoring *drift* & kalibrasi (`ECE > 0,05` batas *rollback*). Status artikel: **`SUBMITTED`** pada OJS *Jurnal Buana Informatika* (UAJY, SINTA 4, P-ISSN `2087-2534` / E-ISSN `2089-7642`, **Submission ID `17758`**, 31 Desember 2026, berkas `ARTICLE_JOURNAL_ANONYMIZED.docx` File ID `60781`, 2 penulis: Fadli Hifziansyah & Ahmad Tabrani, 35 referensi IEEE `80,0%` jurnal 2023–2026). | `docs/MODEL_CARD.md`, `docs/SUBMISSION_STATUS.md`, `03_P16_DOCUMENTS/Bukti_Submission_OJS_JBI_17758.png`, `03_P16_DOCUMENTS/241730042_Fadli_Hifziansyah_Checklist_P16.pdf` |

---

## 2. Daftar Demonstrasi Langsung (Live Code & Artifact Walkthrough)

1. **Konfigurasi YAML:** `configs/default.yaml` & `src/student_dropout_ml/config.py::load_config` (validasi skema + `config_sha256`).
2. **Pembagian data:** `src/student_dropout_ml/data.py::create_locked_split` & `src/student_dropout_ml/validation.py::validate_split_disjoint`.
3. **Pipeline anti-leakage:** `src/student_dropout_ml/preprocessing.py::build_preprocessor` & `src/student_dropout_ml/models.py::build_pipeline`.
4. **Fungsi evaluasi & manifest:** `src/student_dropout_ml/evaluation.py::evaluate_models_cv`, `compute_oof_calibration`, `compute_subgroup_wilson_audit`, serta `src/student_dropout_ml/reporting.py::validate_evidence_status`.
5. **Sumber CSV & 5 grafik artikel:** `reports/tables/*.csv`, `reports/figures/article_fig01.png` s.d. `article_fig05.png`, dan `docs/ARTICLE_FIGURE_TRACEABILITY.csv`.
6. **Pengujian otomatis:** `pytest -q` (seluruh 6 berkas uji di `tests/`).

---

## 3. Bank 16 Pertanyaan Teknis Dosen dan Jawaban Berbasis Bukti

1. **Di mana *data leakage* prapemrosesan dicegah?** Di `src/student_dropout_ml/preprocessing.py::build_preprocessor` yang dibungkus `Pipeline` di `src/student_dropout_ml/models.py::build_pipeline` dan diuji otomatis oleh `tests/test_pipeline.py`.
2. **Mengapa `Debtor` dan `Tuition fees up to date` dibuang?** Tidak memiliki cap waktu di dokumentasi UCI `#697`; berisiko mencerminkan tunggakan pasca-Semester 1 atau setelah berhenti kuliah (`docs/FEATURE_AVAILABILITY_AUDIT.md`).
3. **Mengapa 6 fitur Semester Kedua dibuang?** Titik prediksi adalah akhir Semester Pertama; memasukkan nilai Semester Kedua melanggar kronologi (*temporal leakage*).
4. **Mengapa memilih Average Precision (AP) sebagai metrik utama?** Kelas *Dropout* timpang (`32,12%`). AP berfokus pada kurva *Precision–Recall* kelas positif tanpa tertutupi banyaknya *True Negative*.
5. **Apa manfaat baseline `DummyClassifier (prior)`?** Menetapkan batas tanpa fitur (`CV AP 0,3213 ± 0,0007`) sehingga lonjakan ke `0,8219` (`+0,5006`) terbukti nyata.
6. **Kenapa pilih `LogisticRegression (C=0,3)` (`0,8219`) bukan `GradientBoosting` (`0,8226`)?** Selisih rata-rata hanya `0,0008` (tidak diuji signifikansi inferensial; `LogReg` unggul di `3/5` lipatan), gap *Train–CV* paling kecil di antara model pembelajar (`+0,0256`), *calibration slope* paling dekat ideal (`0,9817`), interpretabel lewat *log-odds*, dan jauh lebih cepat dilatih.
7. **Apakah anggaran pencarian hyperparameter di *Nested-CV* sama rata?** Tidak. Jumlah kandidat berbeda (`LogReg 6`, `DT 24`, `RF 18`, `GB 24`, `MLP 8`), dicatat terbuka di `docs/DATA_LEAKAGE_AUDIT.md` dan `reports/metrics/experiment_manifest.json`.
8. **Apa hasil negatif terpenting pada eksperimen Anda?** `MLP (no-ES)` pada *Harmonized 5×3 Nested-CV* gagal konvergen di `max_iter=300` (`ConvergenceWarning` di seluruh lipatan), *overfit* (`Train AP 0,9955` vs `CV AP 0,7898`), dan kalibrasi memburuk (`Brier 0,1437`).
9. **Apakah prapemrosesan `MLP (ES)` sepenuhnya bebas kontaminasi internal?** *Outer validation* tetap terisolasi, tetapi `early_stopping=True` memisahkan 10% validasi internal setelah `ColumnTransformer` di-fit pada *outer training fold*. Kami melaporkannya terbuka di `docs/DATA_LEAKAGE_AUDIT.md`.
10. **Mengapa `n = 885` disebut *historical held-out*, bukan *blind test*?** Karena pernah diakses pada P11–P12. Pada tahap UAS/P16 tidak dipakai untuk tuning atau seleksi, hanya evaluasi deskriptif historis.
11. **Mengapa mayoritas *False Positive* berasal dari `Enrolled`?** Karena `17,95%` mahasiswa berstatus `Enrolled` (*right-censored*, hasil akhir belum diketahui) digabung ke kelas `0`; mahasiswa aktif yang prestasi Sem 1-nya sangat rendah (misalnya `#535`) diprediksi berisiko tinggi oleh semua model (`65,79%` FP `LogReg`).
12. **Mengapa AP naik drastis ke `0,9109` saat `Enrolled` dibuang?** Bukan hanya karena hilangnya ambiguitas `Enrolled`, tetapi juga karena prevalensi positif naik dari `32,12%` ke `39,15%` (baseline `Dummy` ikut naik `+0,0702`).
13. **Mengapa kasus `#801` luput di semua lima keluarga model?** Mahasiswa `#801` lulus `8/8` mata kuliah Sem 1 (nilai `12,83`). Pemicu *dropout* pasca-Sem 1 tidak terekam di fitur Semester Pertama.
14. **Kelompok mana yang menerima performa lebih buruk?** Pada ambang `0,50`, Recall Perempuan (`55,4%`) lebih rendah dari Laki-laki (`71,0%`); kelompok usia `> 25 tahun` mencatat FPR jauh lebih tinggi (`16,7%` vs `4,2%` pada `<= 20 tahun`); penerima beasiswa (`n_pos=19`) dan internasional (`n_pos=9`) ditandai `INSUFFICIENT_EVIDENCE`.
15. **Bisakah langsung dipasang di kampus Indonesia?** Belum. Data berasal dari satu politeknik di Portugal tanpa penanda kohort tahun masuk; wajib pelatihan ulang lokal, validasi *out-of-time*, dan kalibrasi ambang sesuai kuota konselor.
16. **Bagaimana membuktikan laporan `reproducibility_summary.json` bukan status `VERIFIED` palsu?** Fungsi `validate_evidence_status()` di `src/student_dropout_ml/reporting.py` memeriksa 10 syarat ketat terhadap `experiment_manifest.json` (`run_id`, `dataset_sha256`, `config_sha256`, `seed`, `package_versions`, dan SHA-256 setiap file keluaran); jika ada metadata hilang, status otomatis menjadi `NOT VERIFIED` atau `FAILED` (diuji di `tests/test_config.py`).
