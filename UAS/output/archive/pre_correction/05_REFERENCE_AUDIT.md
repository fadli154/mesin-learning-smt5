# Laporan Audit Literatur dan Verifikasi Referensi (`05_REFERENCE_AUDIT.md`)

**Gaya Sitasi Rumah Jurnal:** IEEE (`[1]`, `[2]`, ..., `[25]`, diurutkan menurut kemunculan pertama dalam teks sesuai `UAS/Template.docx` P038–P039)  
**Tanggal Verifikasi:** 2026-12-12

---

## 1. Kepatuhan terhadap Ketentuan *Jurnal KONSTELASI* (`Template.docx` P015, P038, P039)

| Kriteria *Jurnal KONSTELASI* | Ketentuan Resmi | Capaian Naskah | Status |
|---|---|---|---|
| **Jumlah Minimal Referensi** | Minimal `15` referensi | **`25` referensi primer** (`[1]` s.d. `[25]`) | **LULUS** |
| **Proporsi Artikel Jurnal Ilmiah** | Minimal `80%` berasal dari jurnal | **`22` dari `25` (`88,0%`)** adalah artikel jurnal *peer-reviewed* (`2` prosiding konferensi internasional terindeks + `1` repositori dataset resmi UCI) | **LULUS** |
| **Kebaruan Referensi (<= 10 Tahun)** | Mayoritas terbitan 10 tahun terakhir, kecuali pustaka fundamental yang sangat penting | **`20` dari `25` (`80,0%`)** terbit dalam rentang **2019–2024**; `5` sisanya adalah rujukan metodologis klasik yang esensial: Saito & Rehmsmeier (2015, PR vs ROC), Pedregosa *et al.* (2011, Scikit-learn), Breiman (2001, Random Forests), Friedman (2001, Gradient Boosting), dan Brown *et al.* (2001, selang kepercayaan Wilson) | **LULUS** |
| **Aturan Penulisan *et al.* (P039)** | *et al.* digunakan hanya jika jumlah penulis **lebih dari enam (> 6)** | Diterapkan ketat: pustaka dengan <= 6 penulis ditulis lengkap (`[6]`, `[16]`, `[20]`), sedangkan pustaka dengan > 6 penulis disingkat *et al.* (`[9]` 9 penulis, `[21]` 10 penulis, `[24]` 16 penulis) | **LULUS** |
| **Keterlacakan DOI / URL Resmi** | Tidak boleh ada referensi atau DOI fiktif | **`24` dari `25`** memiliki DOI resmi terverifikasi Crossref/DataCite/Zenodo; `1` artikel *JMLR* (`[24]`) menggunakan URL arsip resmi `jmlr.org` karena volume 12 JMLR tidak menerbitkan DOI Crossref | **LULUS** |
| **Referensi Yatim / Sitasi Gantung** | Setiap sitasi di teks ada di daftar pustaka & sebaliknya | Seluruh `[1]` s.d. `[25]` dikutip berurutan di badan artikel dan terdaftar lengkap di bagian `Referensi` (`0` yatim, `0` gantung) | **LULUS** |

---

## 2. Pengelompokan Tematik Sintesis Literatur (Bukan Ringkasan Satu-per-Satu)

1. **Prediksi Dini *Dropout* Pendidikan Tinggi dan Pembatasan Horizon Waktu Awal:** `[1]`, `[2]`, `[3]`, `[4]`, `[5]`, `[6]`, `[7]`, `[8]`, `[9]`, `[10]`, `[11]`.
2. **Perbandingan Model Linear, Ansambel Pohon (*Bagging* & *Boosting*), dan Jaringan Saraf pada Data Tabular:** `[12]`, `[13]`, `[14]`, `[15]`, `[16]`.
3. **Pencegahan *Data Leakage*, Validasi Silang Bersarang (*Nested CV*), Evaluasi Kelas Tak Seimbang, dan Kalibrasi Probabilitas:** `[17]`, `[18]`, `[19]`, `[20]`.
4. **Keterjelasan (*Interpretability*), Keadilan Algoritmik Antarsubkelompok, dan Statistik Evaluasi:** `[21]`, `[22]`, `[23]`, `[24]`, `[25]`.
