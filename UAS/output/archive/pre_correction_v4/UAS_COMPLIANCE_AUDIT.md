# Audit Kepatuhan Ketentuan UAS Pembelajaran Mesin (`UAS_COMPLIANCE_AUDIT.md`)

**Berkas Utama:** `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`, `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx`, `UAS/output/reproducibility/`  
**Tanggal Audit:** 2026-12-12

**Aturan Pelabelan Jujur:** Hanya memakai `PASS`, `PARTIAL`, `NOT MET`, `NOT VERIFIABLE`, atau `NOT APPLICABLE`. Audit ini **tidak mengejar skor `PASS` maksimal** dan menandai `PARTIAL` untuk keterbatasan historis maupun pernyataan yang masih menunggu konfirmasi langsung mahasiswa.

---

## 1. Penilaian per Kriteria

| ID | Kriteria Penilaian UAS | Status | Alasan Jujur & Bukti Terverifikasi |
|---|---|---|---|
| **UAS-01** | Identitas mahasiswa & pernyataan integritas | **PARTIAL** | Identitas (`Fadli Hifziansyah`, `241730042`, `5 INF B`, UIN SMH Banten) terverifikasi di Bagian 1 notebook dan Halaman 1 artikel; namun pernyataan integritas pribadi & persetujuan kepengarangan belum ditandatangani langsung oleh penulis (`REMAINING_AUTHOR_ACTIONS.md` `ACT-01`, `ACT-03`). |
| **UAS-02** | Dataset legal, bebas PII, sumber & lisensi | **PASS** | Memakai dataset publik UCI `#697` (`CC BY 4.0`, DOI `10.24432/C5MC89`, sumber `10.3390/data7110146`), LF SHA-256 terverifikasi, `0` PII/kredensial. |
| **UAS-03** | Kelengkapan & eksekusi bersih notebook resmi UAS | **PASS** | `30` sel (`11` sel kode tereksekusi `[1]`..`[11]` dari *fresh kernel*), `0` error, `0` `TODO`, **tidak** memakai `warnings.filterwarnings("ignore", category=UserWarning)`, memuat audit status penghentian & warning MLP (`EARLY_STOPPING_TRIGGERED` vs `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING`), serta memisahkan eksekusi *live* vs skrip eksternal. |
| **UAS-04** | Pencegahan *temporal leakage* & `Pipeline` | **PASS** | `6` kolom Sem-2 dan `2` variabel bayar tanpa cap waktu dikeluarkan; seluruh prapemrosesan dibungkus dalam `Pipeline(ColumnTransformer)` (`228` kolom pada `Dev`). |
| **UAS-05** | Kebersihan *Test Set* sebagai *blind test* sekali pakai | **PARTIAL** | **Keterbatasan historis tak terpulihkan:** partisi uji `n = 885` pernah digunakan pada P11–P12 (`TEST_SET_USAGE_AUDIT.md`). Pemilihan model, `5×3 Nested-CV`, kalibrasi OOF, dan *benchmark* waktu diisolasi di `Dev` (`n = 3.539`), dan `n = 885` disajikan jujur sebagai perbandingan deskriptif historis. |
| **UAS-06** | Kesetaraan perbandingan model, MLP, & reproduksibilitas | **PARTIAL** | Protokol `5×3 Nested-CV` menyamakan skema validasi, `Pipeline`, dan metrik `AP`, tetapi anggaran kandidat berbeda (`6` vs `24` vs `18` vs `24` vs `8`) serta `MLP no-ES` berstatus `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING` (`120` inner + `5` outer = `125` peringatan di `max_iter=300`) dan *overfit* (`Train AP 0,9955` vs `CV AP 0,7898`). Reproduksibilitas teknis lokal lulus `pytest`, `verify_reproduction.py`, `validate_claim_evidence.py`, dan `final_corrective_validation.py`. |
| **UAS-07** | Analisis kesalahan faktual, audit subkelompok, & *Model Card* | **PASS** | Empat kasus kesalahan dijelaskan faktual tanpa mengarang pemulihan/penyebab, 11 subkelompok + 2 kelas negatif ber-95% Wilson CI (`INSUFFICIENT_EVIDENCE` pada sel kecil), sensitivitas eksploratif non-kausal, dan `model_card.md` tersinkronkan. |
| **UAS-08** | Kesesuaian artikel terhadap `Template.docx`, matriks klaim, & referensi | **PASS** | `.docx`/`.pdf` mengikuti jarak paragraf persis `Template.docx` (`79,4 / 28,4 / 6,0 pt`), panjang `15` halaman Word COM (`<= 15`), `191`/`191` kata isi abstrak, `5` figur 300 DPI, `7` tabel bebas border vertikal, `04_CLAIM_EVIDENCE_MATRIX.csv` lulus validasi semantik + anchor artikel (`17/17`), serta `05_REFERENCE_AUDIT.md` merinci verifikasi seluruh `25` rujukan. |
| **UAS-09** | Pengungkapan AI & kontribusi penulis | **PARTIAL** | Peran `Antigravity` dan `ChatGPT` diungkapkan transparan (`AI_USAGE_DISCLOSURE.md`), tetapi pernyataan kontribusi individu (`CONTRIBUTION_STATEMENT.md`) tetap memerlukan peninjauan & persetujuan langsung penulis (`ACT-02`, `ACT-04`). |
| **UAS-10** | Bukti proses editorial jurnal | **NOT APPLICABLE** | Naskah berstatus **`Draf penelitian / belum disubmit` (*Not submitted*)**; tidak ada tanggal submission, nomor manuskrip, maupun korespondensi editor rekaan. |

---

## 2. Rekapitulasi Status Jujur

- **Total `PASS`:** `5` (`UAS-02`, `UAS-03`, `UAS-04`, `UAS-07`, `UAS-08`)
- **Total `PARTIAL`:** `4` (`UAS-01`, `UAS-05`, `UAS-06`, `UAS-09`)
- **Total `NOT MET`:** `0`
- **Total `NOT VERIFIABLE`:** `0`
- **Total `NOT APPLICABLE`:** `1` (`UAS-10`)
