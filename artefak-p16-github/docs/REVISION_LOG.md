# Log Revisi Proyek dan Artikel (P11–P16)

Catatan ini merangkum perubahan substantif dari tahap eksperimen awal hingga paket artefak akhir Pertemuan 16.

| Tahap | Tanggal | Perubahan Utama | Bukti / Artefak Terkait |
|---|---|---|---|
| P11–P12 | 2026-11 | Eksplorasi awal UCI `#697`, pembatasan 28 fitur akhir Semester Pertama, evaluasi baseline dan kandidat awal (termasuk evaluasi awal partisi uji `n = 885` yang kemudian diungkapkan secara transparan). | `docs/DATA_LEAKAGE_AUDIT.md`, `docs/FEATURE_AVAILABILITY_AUDIT.md` |
| P13 | 2026-12 | Penambahan eksperimen `MLPClassifier` dengan *early stopping*, perbaikan isolasi split internal 3-seed, dan perbaikan interpretasi waktu komputasi serta label grafik. | `src/student_dropout_ml/models.py` |
| P14 | 2026-12 | Pemfaktoran ulang menjadi proyek modular end-to-end dengan `Pipeline`, unit test, *Model Card*, dan analisis sensitivitas tanpa kelas `Enrolled` beserta audit subkelompok Wilson 95% CI. | `src/student_dropout_ml/`, `docs/MODEL_CARD.md` |
| UAS | 2026-12 | Penambahan pembanding `RandomForest` dan `GradientBoosting` (default & Nested-CV), protokol *Harmonized 5×3 Nested-CV*, *Dev-only timing benchmark* tanpa akses `X_test`, audit konvergensi MLP, kalibrasi OOF, serta pemutakhiran 30 referensi terverifikasi (termasuk literatur 2026) pada naskah format KONSTELASI (DOCX & PDF). | `reports/tables/`, `docs/REFERENCES.md`, `docs/CLAIMS_EVIDENCE_MATRIX.csv` |
| P15 | 2026-12 | Penyusunan slide presentasi 10 halaman, *elevator pitch* 60 detik, dan lembar *peer review*. Berdasarkan sesi tanya jawab P15 (pertanyaan mengenai pemilihan `LogisticRegression` vs `GradientBoosting`, penghapusan `Debtor` & `Tuition fees up to date`, serta syarat penerapan di kampus Indonesia), klarifikasi diperkuat di dokumentasi dan artikel. | `docs/VIVA_GUIDE.md`, `docs/MODEL_CARD.md` |
| P16 | 2026-12-27 | Pembuatan repositori bersih siap GitHub (`artefak-p16-github/`) dengan kode modular `src/student_dropout_ml/`, skrip unduh data resmi UCI dengan verifikasi SHA-256, 4 notebook tanpa *fallback* angka manual, 5 berkas uji `pytest`, *Data Card*, *Audit Feature Availability*, *Audit Data Leakage*, *Claims-Evidence Matrix* 8 kolom, *Viva Guide* lengkap, serta pembaruan `Checklist_P16.pdf` berstatus jujur (`PASS / PARTIAL / NOT VERIFIED / FAIL`). | Seluruh isi repositori `artefak-p16-github/` |
