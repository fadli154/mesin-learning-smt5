# Laporan Audit Literatur dan Verifikasi Referensi (`05_REFERENCE_AUDIT.md`)

**Gaya Sitasi Rumah Jurnal:** IEEE (`[1]`, `[2]`, ..., `[25]`, diurutkan menurut kemunculan pertama dalam teks sesuai `UAS/Template.docx` P038–P039)  
**Tanggal Verifikasi:** 2026-12-12

---

## 1. Kepatuhan terhadap Ketentuan *Jurnal KONSTELASI* (`Template.docx` P015, P038, P039)

| Kriteria *Jurnal KONSTELASI* | Ketentuan Resmi | Capaian Naskah | Status |
|---|---|---|---|
| **Jumlah Minimal Referensi** | Minimal `15` referensi | **`25` referensi primer** (`[1]` s.d. `[25]`) | **PASS** |
| **Proporsi Artikel Jurnal Ilmiah** | Minimal `80%` berasal dari jurnal | **`22` dari `25` (`88,0%`)** adalah artikel jurnal *peer-reviewed* (`2` prosiding konferensi internasional + `1` repositori dataset resmi UCI) | **PASS** |
| **Kebaruan Referensi (<= 10 Tahun)** | Mayoritas terbitan 10 tahun terakhir, kecuali pustaka fundamental | **`20` dari `25` (`80,0%`)** terbit **2019–2024**; `5` pustaka metodologis klasik: Saito & Rehmsmeier (2015), Pedregosa *et al.* (2011), Breiman (2001), Friedman (2001), Brown *et al.* (2001) | **PASS** |
| **Aturan Penulisan *et al.* (P039)** | *et al.* hanya jika jumlah penulis **> 6** | Pustaka dengan <= 6 penulis ditulis lengkap (`[6]`, `[16]`, `[20]`); > 6 penulis disingkat *et al.* (`[9]`, `[21]`, `[24]`) | **PASS** |
| **Keterlacakan DOI / URL Resmi** | Tidak boleh ada referensi atau DOI fiktif | **`24` dari `25`** memiliki DOI aktif Crossref/DataCite/Zenodo; `1` artikel *JMLR* (`[24]`) memakai URL arsip resmi `jmlr.org` | **PASS** |
| **Referensi Yatim / Sitasi Gantung** | Seluruh sitasi cocok 1-ke-1 dengan daftar pustaka | Seluruh `[1]`–`[25]` dikutip berurutan di badan artikel dan terdaftar lengkap di `Referensi` (`0` yatim, `0` gantung) | **PASS** |

---

## 2. Transparansi Kedalaman Verifikasi Isi (*Content Verification Disclosure*)

Sesuai disiplin integritas ilmiah, tingkat verifikasi masing-masing rujukan dicatat secara jujur:
1. **Verifikasi Dokumen / Sumber Penuh (`[8]`, `[23]`, `[24]`):** Data resmi UCI ID `#697` (`[23]`) dan skema dataset Realinho *et al.* (`[8]`) serta pustaka `scikit-learn` (`[24]`) diperiksa langsung melalui berkas dataset lokal (`dataset-asli.csv`), metadata repositori, dan API aktual saat eksekusi.
2. **Verifikasi Metadata & Abstrak Penerbit (`[1]`–`[7]`, `[9]`–`[22]`, `[25]`):** Judul, daftar penulis, tahun, *venue*, volume, nomor, halaman, serta DOI diverifikasi ke catatan resmi Crossref/DataCite/Zenodo/penerbit, dan kesesuaian klaim paragraf diselaraskan dengan ringkasan resmi/abstrak artikel. **Pengungkapan:** Naskah PDF penuh pihak ketiga untuk seluruh rujukan tidak diunduh atau dibaca baris demi baris; dukungan rinci pada naskah berbayar/pihak ketiga yang belum diunduh ditandai sebagai *terverifikasi melalui metadata dan abstrak resmi penerbit (naskah penuh belum diaudit)*.

---

## 3. Kesesuaian Klaim per Gugus Tematik

1. **Konteks *Dropout* & Prediksi Tahap Awal (`[1]`–`[6]`):** Mendukung urgensi intervensi dini sebelum tahun kedua dan pemisahan eksperimen antar-tahap studi (Semester 1 vs semester lanjut).
2. **Dataset & Studi Pembanding Pendidikan Tinggi Portugal/Global (`[7]`–`[11]`, `[23]`):** Mendukung komposisi `4.424` mahasiswa di Polytechnic Institute of Portalegre serta relevansi variabel akademik awal.
3. **Teori & Tolok Ukur Tabular (`[12]`–`[16]`):** Mendukung sifat *bagging* `Random Forest` (`[12]`), *boosting* sekuensial (`[13]`), serta temuan komparatif bahwa `MLP` kerap tidak melampaui model berbasis pohon/klasik pada data tabular (`[14]`–`[16]`).
4. **Metodologi Validasi, Metrik Tak Seimbang, Kalibrasi, XAI & Keadilan (`[17]`–`[22]`, `[24]`–`[25]`):** Mendukung taksonomi *temporal/preprocessing leakage* dan pemakaian ulang *test set* (`[17]`), bias seleksi pada *flat CV* (`[18]`), keunggulan `AP`/`PR` dibanding `ROC` pada kelas timpang (`[19]`), `Brier Score` & kalibrasi (`[20]`), keterjelasan XAI pendidikan (`[21]`), audit subkelompok (`[22]`), dan rumus interval Wilson 95% (`[25]`).
