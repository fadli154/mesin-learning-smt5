# Laporan Kualitas Akhir (`FINAL_QUALITY_REPORT.md`)

**Naskah:** *Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama*
**Penulis:** Fadli Hifziansyah (NIM 241730042, 5 INF B), Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten
**Jurnal sasaran:** KONSTELASI: Konvergensi Teknologi dan Sistem Informasi (SINTA 4; P-ISSN 2776-3102, E-ISSN 2776-3374)
**Status naskah:** draf siap kirim. **Belum disubmit**, belum direview, dan belum diterima.
**Tanggal:** 2026-12-12

## 1. Berkas final

| Berkas | Ukuran | SHA-256 |
|---|---:|---|
| `manuscript/Artikel_Ilmiah_UAS_Final.docx` | 824.323 byte | `73F7AD2E0085232002E97649C067A628394122605448F5417231A7174FADED80` |
| `manuscript/Artikel_Ilmiah_UAS_Final.pdf` | 920.166 byte | `50F90149853A5FF3F30C21F5C14220F283EEF0C7C6ABC48127F692796F0A5443` |
| `manuscript/Artikel_Ilmiah_UAS_Final.md` | 60.125 byte | `C3CFE8B8591E8F6AE6F211AFA065CF0F1EF5BE359726FA06B94155C84122BFD3` |

PDF diekspor langsung dari `.docx` melalui Microsoft Word 16.0 dan berjumlah 15 halaman.

## 2. Ringkasan audit

| Audit | Berkas | Hasil |
|---|---|---|
| Inventaris workspace | `01_WORKSPACE_AUDIT.md` | Lengkap; sumber angka utama dipetakan ke artefak P14 dan eksperimen ekstensi UAS |
| Penggunaan skill | `02_SKILL_USAGE_AUDIT.md` | anti-ai-writing, humanizer, skill-advisor, dan literature-search dibaca dan diterapkan |
| Gaya template | `03_TEMPLATE_STYLE_AUDIT.md` | Aturan KONSTELASI diekstrak dari `UAS/Template.docx` |
| Klaim dan bukti | `04_CLAIM_EVIDENCE_MATRIX.csv` | 15 gugus klaim, masing-masing terhubung ke CSV/JSON/kode |
| Referensi | `05_REFERENCE_AUDIT.md`, `references_verified.csv`, `references.bib` | 25 rujukan diverifikasi ke metadata penerbit/Crossref; 22/25 (88,0%) artikel jurnal |
| Ilmiah | `audits/SCIENTIFIC_AUDIT.md` | PASS setelah empat koreksi kalimat (lihat bagian 3) |
| Sitasi | `audits/CITATION_AUDIT.md` | [1]–[25] berurutan kemunculan, tanpa rujukan yatim |
| Bahasa | `audits/LANGUAGE_AUDIT.md` | Tanpa em-dash di prosa naskah, tanpa frasa klise yang dilarang (gerbang otomatis) |
| Format | `audits/FORMATTING_AUDIT.md` | 16/16 ketentuan template terpenuhi |
| Kepatuhan UAS | `audits/UAS_COMPLIANCE_AUDIT.md` | 8/8 ketentuan terpenuhi |

## 3. Perubahan pada putaran akhir

1. Lebar kolom "Status Bukti" di Tabel 6 dinaikkan dari 21 ke 27 mm agar `SCREENING_OK` dan `SINGLE_CLASS` tidak terpotong.
2. Subbab 3.2 dikoreksi: Regresi Logistik tertinggi di Test Set pada AP, ROC-AUC, Recall, F1, dan Brier, sedangkan MLP tertinggi pada Precision (0,8500) dan Specificity (0,9501). Versi sebelumnya keliru menyebut "seluruh metrik utama".
3. Kata "membuktikan" pada temuan observasional diganti "menunjukkan"; klaim penyebab putus studi kasus #801 dihapus karena tidak ada di data.
4. Rasio waktu "seperdua puluh lima" diganti "sekitar seperdua puluh empat" sesuai Tabel 3.
5. Baris CLM-12 di matriks klaim diperbaiki (kolom bergeser akibat koma tanpa kutip).
6. Skrip build naskah, gambar, dan inspeksi disalin ke `scripts/` supaya hasil dapat dibangun ulang.

## 4. Integritas sumber

- Tidak ada berkas di `Pertemuan 11/` sampai `Pertemuan 14/` yang berubah sejak pekerjaan UAS dimulai (dicek dengan `LastWriteTime` > 2026-12-12 12:45: 0 berkas).
- `dataset-asli.csv` di root dan di folder P11–P14 bertanggal 2026-11-26, tidak tersentuh.
- `UAS/Template.docx` hanya disalin; SHA-256 saat ini `1609D975D2DAF99C76EC598ECADBEBDB6FA7FF24EDD7B280B86DEE93F9D3A7DA`.

## 5. Hal yang masih harus dikerjakan penulis sebelum submit

- [ ] Baca ulang seluruh naskah dan pastikan setiap kalimat dipahami dan dapat dipertanggungjawabkan.
- [ ] Konfirmasi ke dosen apakah artikel boleh berpenulis tunggal atau perlu mencantumkan dosen pembimbing.
- [ ] Periksa panduan penulis terbaru di situs KONSTELASI (template bisa berubah) sebelum submit.
- [ ] Naskah sudah tepat 15 halaman; setiap tambahan teks saat revisi perlu diimbangi pemangkasan.
- [ ] Pertimbangkan uji statistik formal (mis. uji berpasangan antar-lipatan) bila reviewer meminta bukti bahwa selisih GB dan LogReg tidak bermakna.
