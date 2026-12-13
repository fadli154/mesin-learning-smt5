# Laporan Audit Literatur dan Klasifikasi Verifikasi 25 Referensi (`05_REFERENCE_AUDIT.md`)

**Gaya Sitasi Rumah Jurnal:** IEEE (`[1]` s.d. `[25]`, diurutkan menurut kemunculan pertama dalam teks sesuai `UAS/Template.docx` P038–P039)  
**Tanggal Verifikasi:** 2026-12-12  
**Berkas Sumber:** `UAS/output/references_verified.csv` & `UAS/output/references.bib`

---

## 1. Kepatuhan terhadap Ketentuan *Jurnal KONSTELASI*

| Kriteria *Jurnal KONSTELASI* | Ketentuan Resmi | Capaian Naskah | Status |
|---|---|---|---|
| **Jumlah Minimal Referensi** | Minimal `15` referensi | **`25` referensi primer** (`[1]` s.d. `[25]`) | **PASS** |
| **Proporsi Artikel Jurnal Ilmiah** | Minimal `80%` berasal dari jurnal | **`22` dari `25` (`88,0%`)** artikel jurnal (`2` prosiding + `1` repositori UCI) | **PASS** |
| **Kebaruan Referensi (<= 10 Tahun)** | Mayoritas terbitan 10 tahun terakhir | **`20` dari `25` (`80,0%`)** terbit **2019–2024** + `5` klasik fundamental | **PASS** |
| **Aturan Penulisan *et al.* (P039)** | *et al.* hanya jika jumlah penulis **> 6** | Penulis `<= 6` ditulis lengkap; `> 6` pakai *et al.* (`[9]`, `[21]`, `[24]`) | **PASS** |
| **Keterlacakan DOI / URL Resmi** | Tanpa referensi atau DOI fiktif | `24` DOI terverifikasi Crossref/DataCite/Zenodo + `1` URL resmi JMLR (`[24]`) | **PASS** |
| **Referensi Yatim / Sitasi Gantung** | Cocok 1-ke-1 dengan badan artikel | `[1]`–`[25]` menaik ketat, `0` yatim, `0` gantung | **PASS** |

---

## 2. Definisi Kategori Kedalaman Verifikasi

- **`Metadata verified`:** Judul, penulis, tahun, *venue*, volume/isu/halaman, serta DOI/URL dicocokkan dengan catatan resmi Crossref, DataCite, Zenodo, atau penerbit.
- **`Abstract reviewed`:** Abstrak resmi penerbit/repositori diperiksa untuk memastikan klaim tematik dalam naskah tidak menyimpang dari ruang lingkup abstrak.
- **`Full text reviewed`:** Dokumen/sumber penuh diperiksa langsung di ruang kerja (hanya berlaku bagi `[8]`/`[23]` skema UCI `#697` serta `[24]` dokumentasi API `scikit-learn` yang dijalankan; naskah berbayar/pihak ketiga lainnya ditandai `No (metadata/abstrak saja)` agar tidak mengklaim pembacaan teks penuh yang tidak dilakukan).
- **`Claim support verified`:** Kesesuaian klaim di artikel terhadap bukti pada tingkat verifikasi tersebut.

---

## 3. Tabel Klasifikasi Verifikasi Seluruh 25 Referensi

| No | Sitasi Singkat | DOI / URL Resmi | Metadata Verified | Abstract Reviewed | Full Text Reviewed | Claim Support Verified | Batas Verifikasi & Klaim yang Didukung |
|---:|---|---|:---:|:---:|:---:|:---:|---|
| `[1]` | Alyahyan & Düştegör (2020) | `10.1186/s41239-020-0177-7` | Yes | Yes | No (OA/metadata) | Yes (scope abstrak) | Urgensi prediksi dini kesuksesan akademik & intervensi awal |
| `[2]` | Behr *et al.* (2020) | `10.1515/jbnst-2019-0006` | Yes | Yes | No (paywalled) | Yes (scope abstrak) | Biaya putus studi & pendekatan Random Forest pada dropout |
| `[3]` | Bañeres *et al.* (2020) | `10.3390/app10134427` | Yes | Yes | No | Yes (scope abstrak) | Sistem peringatan dini (*early warning system*) pendidikan tinggi |
| `[4]` | Berens *et al.* (2019) | `10.5281/zenodo.3594771` | Yes | Yes | No | Yes (scope abstrak) | Prediksi administratif awal setelah ujian semester pertama |
| `[5]` | Kemper *et al.* (2020) | `10.1080/21568235.2020.1718520` | Yes | Yes | No | Yes (scope abstrak) | Perbandingan Regresi Logistik dan Decision Tree pada ujian awal |
| `[6]` | Fernández-García *et al.* (2021) | `10.1109/ACCESS.2021.3115851` | Yes | Yes | No | Yes (scope abstrak) | Pemisahan eksperimen menurut tahap ketersediaan waktu fitur |
| `[7]` | Martins *et al.* (2021) | `10.1007/978-3-030-72657-7_16` | Yes | Yes | No (paywalled) | Yes (scope abstrak) | Studi kasus institusi Portugal perintis dataset |
| `[8]` | Realinho *et al.* (2022) | `10.3390/data7110146` | Yes | Yes | **Yes (skema & metadata UCI)** | **Yes (terverifikasi penuh)** | Deskripsi resmi 4.424 mahasiswa & 3 kelas `Graduate/Dropout/Enrolled` |
| `[9]` | Christou *et al.* (2023) | `10.1016/j.eswa.2023.120079` | Yes | Yes | No | Yes (scope abstrak) | Pemodelan pembelajaran mesin untuk deteksi dini mahasiswa |
| `[10]` | Vaarma & Li (2024) | `10.1016/j.techsoc.2024.102474` | Yes | Yes | No | Yes (scope abstrak) | Dinamika akurasi lintas horizon waktu pengamatan studi awal |
| `[11]` | Huynh-Cam *et al.* (2024) | `10.1108/JARHE-10-2023-0461` | Yes | Yes | No (paywalled) | Yes (scope abstrak) | Prediksi dini mahasiswa tahun pertama & faktor awal |
| `[12]` | Breiman (2001) | `10.1023/A:1010933404324` | Yes | Yes | No | Yes (teori baku) | Konsep *bagging* & reduksi varians pada `Random Forest` |
| `[13]` | Friedman (2001) | `10.1214/aos/1013203451` | Yes | Yes | No | Yes (teori baku) | Konsep koreksi residual sekuensial pada `Gradient Boosting` |
| `[14]` | Shwartz-Ziv & Armon (2022) | `10.1016/j.inffus.2021.11.011` | Yes | Yes | No | Yes (scope abstrak) | Perbandingan jaringan saraf dan model pohon pada data tabular |
| `[15]` | Grinsztajn *et al.* (2022) | `10.52202/068431-0037` | Yes | Yes | No | Yes (scope abstrak) | Bias induktif MLP dibanding ansambel pohon pada data tabular sedang |
| `[16]` | Borisov *et al.* (2024) | `10.1109/TNNLS.2022.3229161` | Yes | Yes | No | Yes (scope abstrak) | Survei model linear, pohon, jaringan saraf, dan biaya komputasi |
| `[17]` | Kapoor & Narayanan (2023) | `10.1016/j.patter.2023.100804` | Yes | Yes | No | Yes (scope abstrak) | Taksonomi kebocoran prapemrosesan, waktu, & pemakaian ulang uji |
| `[18]` | Vabalas *et al.* (2019) | `10.1371/journal.pone.0224365` | Yes | Yes | No | Yes (scope abstrak) | Bias optimisme K-Fold datar & kebutuhan `Nested Cross-Validation` |
| `[19]` | Saito & Rehmsmeier (2015) | `10.1371/journal.pone.0118432` | Yes | Yes | No | Yes (scope abstrak) | Kepekaan kurva *Precision-Recall* dan *AP* pada kelas timpang |
| `[20]` | Silva Filho *et al.* (2023) | `10.1007/s10994-023-06336-7` | Yes | Yes | No | Yes (scope abstrak) | Evaluasi kalibrasi probabilitas dan *Brier Score* |
| `[21]` | Khosravi *et al.* (2022) | `10.1016/j.caeai.2022.100074` | Yes | Yes | No | Yes (scope abstrak) | Keterjelasan (*Explainable AI*) dalam sistem pendukung pendidikan |
| `[22]` | Baker & Hawn (2022) | `10.1007/s40593-021-00285-9` | Yes | Yes | No | Yes (scope abstrak) | Audit kesenjangan performa lintas subkelompok demografis di pendidikan |
| `[23]` | Realinho *et al.* (2021, UCI) | `10.24432/C5MC89` | Yes | Yes | **Yes (dataset lokal diverifikasi)** | **Yes (terverifikasi penuh)** | Repositori resmi `4.424 × 37` berlisensi `CC BY 4.0` (`dataset-asli.csv`) |
| `[24]` | Pedregosa *et al.* (2011) | `jmlr.org/papers/v12/pedregosa11a.html` | Yes | Yes | **Yes (API scikit-learn 1.9.1)** | **Yes (terverifikasi penuh)** | Implementasi `Pipeline`, `ColumnTransformer`, estimator, dan CV |
| `[25]` | Brown *et al.* (2001) | `10.1214/ss/1009213286` | Yes | Yes | No | Yes (teori baku) | Rumus interval kepercayaan proporsi binomial Wilson 95% |
