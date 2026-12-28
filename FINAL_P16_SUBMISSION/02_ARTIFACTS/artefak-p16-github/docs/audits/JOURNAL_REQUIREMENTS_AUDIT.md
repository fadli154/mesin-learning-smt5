# Audit Kesiapan Jurnal dan Pemisahan Status Kesiapan

Tanggal pemeriksaan: `2026-12-28`  
Jurnal sasaran: **KONSTELASI: Konvergensi Teknologi dan Sistem Informasi** (Universitas Atma Jaya Yogyakarta)

## 1. Verifikasi Sumber Resmi Jurnal

| Aspek | Hasil Verifikasi | Sumber |
|---|---|---|
| Akreditasi SINTA | **SINTA 4** | Portal SINTA resmi (`https://sinta.kemdiktisaintek.go.id/journals/profile/11794`, ID `11794`) |
| P-ISSN / E-ISSN | `2776-3102` / `2776-3374` | Portal SINTA resmi |
| Ruang lingkup | Sistem Informasi, Teknologi Informasi, Kecerdasan Buatan / Pembelajaran Mesin Terapan | Sesuai dengan topik prediksi dini *dropout* mahasiswa |
| Template naskah | `Template_Jurnal_KONSTELASI.docx` (A4, gaya Normal 11 pt) | Berkas template resmi yang disertakan pada paket |
| Catatan konflik format | Template DOCX memakai 11 pt (PDF Word `15` halaman, Pendahuluan mulai halaman 2), sedangkan halaman panduan OJS menyebut 12 pt spasi tunggal; rendering LibreOffice dapat menjadi `16` halaman | Didokumentasikan secara transparan untuk dikonfirmasi penulis sebelum unggah OJS |
| Versi anonim (*double-blind*) | `ARTICLE_JOURNAL_ANONYMIZED.docx` & `.pdf` telah disiapkan terpisah dari `ARTICLE_CLASSROOM_AUTHOR_VERSION.docx` & `.pdf` | `01_ARTICLE/journal_anonymized_version/` |
| Referensi | 30 referensi IEEE terverifikasi (`29/29` DOI via OpenAlex + 1 JMLR resmi; `30/30` disitasi di badan artikel; `8 FULL_TEXT_VERIFIED`, `22 ABSTRACT_REVIEWED`) | `docs/audits/REFERENCE_VERIFICATION.csv` |
| Pemeriksaan *similarity* | `Formal similarity verification not available in current evidence package.` | Belum tersedia laporan Turnitin/iThenticate resmi |
| Persetujuan penulis | `F. Hifziansyah` tercantum di naskah; persetujuan *co-author* `Ahmad Tabrani` masih `PENDING CONFIRMATION` | `docs/AUTHOR_CONTRIBUTIONS.md` |
| Status pengiriman OJS | **`NOT SUBMITTED`** | Tidak ada ID naskah OJS maupun LoA |

## 2. Pemisahan Tegas Tiga Status Kesiapan

| Target | Status | Alasan Berbasis Bukti |
|---|---|---|
| **1. Classroom Readiness (Pengumpulan P16 / UAS)** | **`READY WITH DISCLOSURES`** | Seluruh luaran wajib dosen lengkap (artikel versi penulis DOCX/PDF, Refleksi 800–1.200 kata DOCX/PDF, Checklist 12 kriteria jujur DOCX/PDF, Status & Revisi DOCX/PDF, Viva Guide, 4 notebook *fresh-kernel*, 6 berkas uji `pytest` lulus penuh, dataset CC BY 4.0 disertakan untuk reproduksi offline). Status *with disclosures* karena artikel berstatus `NOT SUBMITTED` dan partisi uji historis `n=885` pernah diakses pada P11–P12. |
| **2. GitHub Public Readiness** | **`NOT READY UNTIL FINAL APPROVAL`** | Kode modular, `configs/default.yaml`, manifest hash ketat, 0 path absolut pribadi, 0 API key/token, `.gitignore` valid, dan `README_GITHUB_PUBLIC.md` tersanitasi sudah disiapkan. Status tetap `NOT READY UNTIL FINAL APPROVAL` selama pilihan `LICENSE` dan keputusan akhir publikasi identitas akademik (NIM/email) belum disetujui penulis. |
| **3. Journal Submission Readiness (OJS KONSTELASI)** | **`NOT READY`** | Masih memerlukan 3 prasyarat non-teknis: (a) persetujuan tertulis kepengarangan & urutan penulis bersama dosen pengampu (`Ahmad Tabrani`), (b) laporan *similarity* resmi kampus (Turnitin/sejenis), dan (c) konfirmasi final format 11 pt vs 12 pt OJS sebelum unggah memakai versi anonim. |
