# Audit Kepatuhan Ketentuan UAS Pembelajaran Mesin (`UAS_COMPLIANCE_AUDIT.md`)

**Berkas Evaluasi Utama:**
- Notebook resmi: `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`
- Naskah final: `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` (`.pdf` / `.md`)
- Paket kode portabel: `UAS/output/reproducibility/`
**Tanggal Audit:** 2026-12-12

**Aturan Label Kepatuhan (Ketat):**  
Setiap butir kriteria hanya memakai salah satu dari lima status berikut: **`PASS`**, **`PARTIAL`**, **`NOT MET`**, **`NOT VERIFIABLE`**, atau **`NOT APPLICABLE`**.

---

## 1. Tabel Penilaian Kepatuhan UAS

| ID | Kriteria Penilaian UAS | Status | Bukti Terverifikasi & Catatan Jujur |
|---|---|---|---|
| **UAS-01** | Identitas mahasiswa & pernyataan integritas | **PASS** | Bagian 1 notebook & metadata artikel mencatat lengkap nama (`Fadli Hifziansyah`), NIM (`241730042`), kelas (`5 INF B`), institusi (`UIN Sultan Maulana Hasanuddin Banten`), calon jurnal KONSTELASI (`SINTA 4`), status `Not submitted`, serta penanda `[PERLU VERIFIKASI PENULIS]` untuk konfirmasi akhir oleh mahasiswa. |
| **UAS-02** | Dataset legal, bebas PII, verifikasi sumber, & dokumentasi lisensi | **PASS** | Memakai dataset publik UCI ID `#697` (*Predict Students' Dropout and Academic Success*, lisensi `CC BY 4.0`, DOI `10.24432/C5MC89`, artikel sumber `10.3390/data7110146`), 0 PII, 0 kredensial/token, serta checksum LF SHA-256 `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71` terverifikasi ulang. |
| **UAS-03** | Kelengkapan eksekusi notebook resmi UAS (`0` error, `0` penanda `TODO`) | **PASS** | `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` dibangun ulang menjadi 18 bagian resmi (`30` sel total, `11` sel kode dieksekusi berurutan `[1]`..`[11]` dari *fresh kernel*), 0 error, 0 `TODO`, Bagian 2 = `219` kata (`200–300`), Bagian 16 = `307` kata (`300–500`), *live CV max diff* `< 1e-6`. |
| **UAS-04** | Pencegahan *temporal leakage* & enkapsulasi *preprocessing* dalam `Pipeline` | **PASS** | `6` kolom Semester Kedua dan `2` kolom pembayaran tanpa cap waktu (`Debtor`, `Tuition fees up to date`) dikecualikan; seluruh imputasi, `StandardScaler`, dan `OneHotEncoder(handle_unknown='ignore')` dibungkus dalam `Pipeline(ColumnTransformer)` (`228` kolom pasca-transformasi di *Development Set*). |
| **UAS-05** | Kebersihan *Test Set* sebagai *blind test* murni sekali pakai | **PARTIAL** | **Penyimpangan historis tidak terpulihkan:** Indeks partisi uji `n = 885` (`20%`, `SEED = 42`) telah dievaluasi pada Pertemuan 11 dan Pertemuan 12 (`TEST_SET_USAGE_AUDIT.md`). Mitigasi dilakukan dengan memindahkan pemilihan model, tuning `Nested-CV`, kalibrasi OOF, dan *benchmark* waktu (`Dev-only`) sepenuhnya ke *Development Set* (`n = 3.539`), serta menamai hasil `n = 885` secara jujur sebagai *perbandingan deskriptif pada partisi uji historis*, bukan *blind test* baru. |
| **UAS-06** | Perbandingan adil lintas keluarga algoritma & reproduksibilitas | **PASS** | Satu *baseline* (`DummyClassifier`) dan empat keluarga model (`LogisticRegression`, `DecisionTree`, `RandomForest`, `GradientBoosting`, `MLPClassifier`) dievaluasi pada *5-Fold CV* yang identik serta protokol penyetaraan *Harmonized 5×3 Nested-CV*. Seluruh unit test (`6 passed in 2.43s`) dan `verify_reproduction.py` (`7/7 TECHNICAL_PASS`) lulus di paket portabel `reproducibility/` tanpa path absolut pribadi aktif. |
| **UAS-07** | Analisis kesalahan, audit subkelompok, sensitivitas, & *Model Card* | **PASS** | Menyajikan 4 studi kasus anonim lintas keluarga, audit 11 subkelompok + 2 kelas negatif ber-95% Wilson CI (`tables/tabel06_audit_subkelompok_wilson_95ci.csv` dengan status `INSUFFICIENT_EVIDENCE` pada sel kecil), sensitivitas eksploratif non-kausal tanpa `Enrolled`, dan `UAS/output/model_card.md` lengkap. |
| **UAS-08** | Artikel ilmiah sesuai templat KONSTELASI, matriks klaim, & audit rujukan | **PASS** | Naskah `.docx`/`.pdf` berpanjang tepat `15` halaman (`<= 15`), abstrak ID `196` kata isi / EN `200` kata isi (`<= 200`), 5 gambar berwarna 300 DPI, 7 tabel bebas garis vertikal, sitasi IEEE `[1]`..`[25]` (`88,0%` jurnal, `80,0%` 2019–2024), `04_CLAIM_EVIDENCE_MATRIX.csv` valid 11 kolom, dan `05_REFERENCE_AUDIT.md` membedakan jujur verifikasi metadata penerbit vs pembacaan sumber penuh. |
| **UAS-09** | Penggunaan AI, kontribusi individu, & verifikasi lintas platform | **PASS** | `AI_USAGE_DISCLOSURE.md` dan `CONTRIBUTION_STATEMENT.md` mencatat nyata peran Antigravity, ChatGPT, serta batas tanggung jawab mahasiswa (`[PERLU VERIFIKASI PENULIS]`). |
| **UAS-10** | Bukti proses editorial jurnal (*submission date*, ID manuskrip, korespondensi reviewer) | **NOT APPLICABLE** | Naskah berstatus **`Draf penelitian / belum disubmit` (*Not submitted*)** sehingga tanggal pengiriman, nomor manuskrip, dan balasan editor belum ada dan tidak pernah direkayasa. |

---

## 2. Rekapitulasi Status Kepatuhan

- **Total `PASS`:** `8` butir (`UAS-01`, `UAS-02`, `UAS-03`, `UAS-04`, `UAS-06`, `UAS-07`, `UAS-08`, `UAS-09`)
- **Total `PARTIAL`:** `1` butir (`UAS-05` — pemakaian ulang historis partisi uji `n = 885` sejak P11–P12 tidak dapat dihapus dan wajib dipertahankan sebagai keterbatasan utama naskah)
- **Total `NOT MET`:** `0` butir
- **Total `NOT VERIFIABLE`:** `0` butir
- **Total `NOT APPLICABLE`:** `1` butir (`UAS-10` — naskah belum disubmit ke portal OJS KONSTELASI)

---

## 3. Risiko Sisa yang Harus Diketahui Sebelum Pengumpulan

1. **Keterbatasan historis *Test Set* (`n = 885`):** Pengulas jurnal dapat meminta pengujian di dataset/angkatan baru karena partisi `n = 885` sudah terpakai sebelumnya.
2. **Ketergantungan lingkungan lintas OS/Colab:** Uji reproduksibilitas bersih telah diverifikasi di lingkungan Windows 11 (`Python 3.14.5`, `scikit-learn 1.9.1`); eksekusi di Google Colab atau Linux dengan versi `scikit-learn` lebih lama belum diuji ulang.
3. **Konfirmasi akhir penulis (`[PERLU VERIFIKASI PENULIS]`):** Mahasiswa wajib meninjau bagian pernyataan kontribusi, etika akademik, dan kepenulisan tunggal sebelum mengunggah ke portal tugas atau OJS KONSTELASI.
