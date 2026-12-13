# Audit Kepatuhan Ketentuan UAS Pembelajaran Mesin (`UAS_COMPLIANCE_AUDIT.md`)

**Berkas Utama:** `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`, `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx`, `UAS/output/reproducibility/`  
**Tanggal Audit:** 2026-12-13

**Aturan Pelabelan Jujur:** Hanya memakai `PASS`, `PARTIAL`, `NOT MET`, `NOT VERIFIABLE`, atau `NOT APPLICABLE`. Audit ini **tidak mengejar skor `PASS` maksimal** dan menandai `PARTIAL` untuk keterbatasan historis, batas cakupan pemeriksaan otomatis, maupun pernyataan yang masih menunggu konfirmasi langsung mahasiswa.

---

## 1. Penilaian per Kriteria

| ID | Kriteria Penilaian UAS | Status | Alasan Jujur & Bukti Terverifikasi |
|---|---|---|---|
| **UAS-01** | Identitas mahasiswa & pernyataan integritas | **PARTIAL** | Identitas (`Fadli Hifziansyah`, `241730042`, `5 INF B`, UIN SMH Banten) terverifikasi di Bagian 1 notebook dan Halaman 1 artikel; namun pernyataan integritas pribadi & persetujuan kepengarangan belum ditandatangani langsung oleh penulis (`REMAINING_AUTHOR_ACTIONS.md` `ACT-01`, `ACT-03`). |
| **UAS-02** | Dataset legal, bebas PII, sumber & lisensi | **PASS** | Memakai dataset publik UCI `#697` (`CC BY 4.0`, DOI `10.24432/C5MC89`, sumber `10.3390/data7110146`), LF SHA-256 terverifikasi, `0` PII/kredensial. |
| **UAS-03** | Kelengkapan & eksekusi bersih notebook resmi UAS | **PASS** | `30` sel (`11` sel kode tereksekusi `[1]`..`[11]` dari *fresh kernel*), `0` error, `0` `TODO`, **tidak** memakai `warnings.filterwarnings("ignore", category=UserWarning)`, memisahkan protokol `MLP (ES)` utama (konfigurasi tetap) dari `MLP (no-ES)` pada *5×3 Nested-CV*, serta disinkronkan langsung dengan `build_uas_notebook.py`. |
| **UAS-04** | Pencegahan *temporal leakage* & `Pipeline` | **PASS** | `6` kolom Sem-2 dan `2` variabel bayar tanpa cap waktu dikeluarkan; seluruh prapemrosesan dibungkus dalam `Pipeline(ColumnTransformer)` (`228` kolom fitur pada `Dev n = 3.539`). |
| **UAS-05** | Kebersihan *Test Set* sebagai *blind test* sekali pakai | **PARTIAL** | **Keterbatasan historis tak terpulihkan:** partisi uji `n = 885` pernah dievaluasi pada P11–P12, termasuk pemilihan awal kandidat `LogisticRegression (C = 0,3)` pada P12 (`TEST_SET_USAGE_AUDIT.md`), sehingga kandidat `C = 0,3` tidak diklaim sejak awal dipilih murni tanpa keterlibatan partisi uji. Pada tahap UAS, evaluasi komparatif, *Nested-CV* pohon, konfirmasi internal *5×3 Nested-CV* (`C = 0,3` terpilih di `4/5` lipatan luar), kalibrasi OOF, dan *benchmark* waktu dijalankan di `Dev` (`n = 3.539`), sedangkan `n = 885` disajikan jujur sebagai perbandingan deskriptif historis. |
| **UAS-06** | Kesetaraan perbandingan model, MLP, & reproduksibilitas | **PARTIAL** | Protokol `5×3 Nested-CV` menyamakan skema validasi, `Pipeline`, dan metrik `AP`, tetapi anggaran kandidat berbeda (`6` vs `24` vs `18` vs `24` vs `8`) serta `MLP no-ES` berstatus `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING` (`120` inner + `5` outer = `125` peringatan di `max_iter=300`) dan *overfit* (`Train AP 0,9955` vs `CV AP 0,7898`). Reproduksibilitas teknis lokal lulus `pytest` (`6/6`), `verify_reproduction.py` (`9/9`), `validate_claim_evidence.py`, dan `final_corrective_validation.py` (`8/8` termasuk *live fresh-kernel execution*), namun reproduksi penuh *bit-level* terikat pada `Python 3.14.5 / scikit-learn 1.9.1`. |
| **UAS-07** | Analisis kesalahan faktual, audit subkelompok, & *Model Card* | **PASS** | Empat kasus kesalahan dijelaskan faktual tanpa mengarang pemulihan/penyebab, 11 subkelompok + 2 kelas negatif ber-95% Wilson CI (`INSUFFICIENT_EVIDENCE` pada sel kecil), sensitivitas tanpa `Enrolled` menjelaskan pengaruh kenaikan prevalensi (`32,12% -> 39,15%`, `Dummy AP 0,3213 -> 0,3915`), dan `model_card.md` tersinkronkan. |
| **UAS-08** | Kesesuaian artikel terhadap `Template.docx`, matriks klaim, & referensi | **PARTIAL** | `.docx`/`.pdf` mengikuti jarak paragraf persis `Template.docx` (`79,4 / 28,4 / 6,0 pt`), panjang `15` halaman Word COM (`<= 15`), `196`/`198` kata isi abstrak, `5` figur 300 DPI, `7` tabel bebas border vertikal, `REFERENCE_AUDIT.md` memverifikasi `30` rujukan (`27/30 = 90,0%` jurnal, `8` `FULL_TEXT_VERIFIED` & `22` `ABSTRACT_REVIEWED`, termasuk Duro *et al.* 2026 & Curbani *et al.* 2026), dan `04_CLAIM_EVIDENCE_MATRIX.csv` (`17/17`) lulus validasi terprogram atas path, penempatan seksi/tabel manuskrip, serta asersi seluruh angka sumber (`11 PASS / 4 PARTIAL / 2 MANUAL_REVIEW_REQUIRED / 0 FAIL`). Ditandai **`PARTIAL` secara konservatif** karena skrip validator otomatis tidak melakukan pembuktian semantik bahasa alami menyeluruh sehingga verifikasi kecukupan penalaran naratif akhir tetap memerlukan telaah penulis manusia (`ACT-04`, `ACT-06`). |
| **UAS-09** | Pengungkapan AI & kontribusi penulis | **PARTIAL** | Peran `Antigravity` dan `ChatGPT` diungkapkan transparan (`AI_USAGE_DISCLOSURE.md`), tetapi pernyataan kontribusi individu (`CONTRIBUTION_STATEMENT.md`) tetap memerlukan peninjauan & persetujuan langsung penulis (`ACT-02`, `ACT-04`). |
| **UAS-10** | Bukti proses editorial jurnal | **NOT APPLICABLE** | Naskah berstatus **`Draf penelitian / belum disubmit` (*Not submitted*)**; tidak ada tanggal submission, nomor manuskrip, maupun korespondensi editor rekaan. |

---

## 2. Rekapitulasi Status Jujur

- **Total `PASS`:** `4` (`UAS-02`, `UAS-03`, `UAS-04`, `UAS-07`)
- **Total `PARTIAL`:** `5` (`UAS-01`, `UAS-05`, `UAS-06`, `UAS-08`, `UAS-09`)
- **Total `NOT MET`:** `0`
- **Total `NOT VERIFIABLE`:** `0`
- **Total `NOT APPLICABLE`:** `1` (`UAS-10`)
