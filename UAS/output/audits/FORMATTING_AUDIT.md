# Audit Format Naskah (`FORMATTING_AUDIT.md`)

**Berkas diperiksa:** `manuscript/Artikel_Ilmiah_UAS_Final.docx` dan `manuscript/Artikel_Ilmiah_UAS_Final.pdf`
**Acuan:** `UAS/Template.docx` (KONSTELASI: Konvergensi Teknologi dan Sistem Informasi, Universitas Atma Jaya Yogyakarta)
**Tanggal audit:** 2026-12-12
**Metode:** pembacaan OpenXML dengan `python-docx 1.2.0` (`scripts/inspect_docx.py`), hitung halaman dan ekspor PDF melalui Microsoft Word 16.0 COM (`scripts/export_pdf_word.ps1`), lalu inspeksi visual ke-15 halaman PDF.

## Hasil pemeriksaan

| No | Ketentuan template | Hasil terukur | Status |
|---:|---|---|:---:|
| 1 | Kertas A4 | 210,0 × 297,0 mm | PASS |
| 2 | Margin 1 inci di semua sisi | 25,4 / 25,4 / 25,4 / 25,4 mm | PASS |
| 3 | Satu kolom | `w:cols` tanpa atribut `num` (bawaan Word = 1 kolom) | PASS |
| 4 | Panjang naskah 10–15 halaman | 15 halaman (hitungan Word COM) | PASS (batas atas) |
| 5 | Tanpa header, footer, atau nomor halaman | Teks header dan footer kosong; 0 field `PAGE` | PASS |
| 6 | Judul 17 pt Times New Roman tebal, rata kiri | 17,0 pt, bold, Times New Roman | PASS |
| 7 | Penulis tanpa titik setelah inisial (`F Hifziansyah*1`), afiliasi, e-mail, abstrak, kata kunci menjorok 25 mm | Sesuai; dicek visual pada halaman 1 | PASS |
| 8 | Abstrak dan Abstract ≤ 200 kata, ≤ 5 kata kunci | 195 kata / 199 kata; 5 / 5 kata kunci (gerbang otomatis di skrip build) | PASS |
| 9 | `1. Pendahuluan` dimulai di halaman 1 dan tanpa subbab | Dimulai di halaman 1; tidak ada subjudul di Pendahuluan | PASS |
| 10 | Isi 11 pt, spasi tunggal, rata kanan-kiri; paragraf pertama setelah judul tanpa indentasi, paragraf berikutnya indentasi 5 mm | Diterapkan oleh fungsi `format_para()`; dicek visual | PASS |
| 11 | Desimal koma pada teks berbahasa Indonesia | Teks dan tabel memakai koma (0,8219); Abstract berbahasa Inggris memakai titik | PASS |
| 12 | Tabel: judul di atas, tiga garis horizontal 0,5 pt, tanpa garis vertikal | 7 tabel; 0 border vertikal ditemukan di XML | PASS |
| 13 | Lebar tabel tidak melebihi area cetak (159,2 mm) | Ketujuh tabel tepat 159,0 mm | PASS |
| 14 | Gambar terpusat, label panel (a)/(b)/(c), keterangan di bawah gambar | 4 gambar berwarna (145–150 mm), 300 DPI, dengan marka/pola garis berbeda agar tetap terbaca bila dicetak abu-abu | PASS |
| 15 | Sitasi IEEE berurutan kemunculan, ≥ 15 rujukan, ≥ 80% jurnal | [1]–[25] berurutan (dicek otomatis), 22/25 = 88,0% artikel jurnal | PASS |
| 16 | Tidak ada halaman kosong atau judul yatim di dasar halaman | Tidak ditemukan pada inspeksi visual 15 halaman | PASS |

## Perbaikan yang dilakukan selama audit format

1. **Tabel 6, kolom "Status Bukti" terpotong.** Pada build sebelumnya kolom ini selebar 21 mm sehingga `SCREENING_OK` dan `SINGLE_CLASS` terpecah menjadi dua baris. Lebar kolom diubah menjadi `[27, 20, 22, 26, 26, 11, 27]` mm (total tetap 159 mm). Setelah build ulang, kedua label tampil utuh dalam satu baris (halaman 12).
2. **Klaim berlebih ditemukan saat membaca ulang PDF.** Subbab 3.2 semula menyatakan Regresi Logistik unggul "pada seluruh metrik utama" di Test Set. Data `tables/tabel04_evaluasi_test_set_lintas_keluarga.csv` menunjukkan MLP lebih tinggi pada Precision (0,8500 vs 0,8257) dan Specificity (0,9501 vs 0,9368). Kalimat dikoreksi; `04_CLAIM_EVIDENCE_MATRIX.csv` (CLM-12) dan `01_WORKSPACE_AUDIT.md` ikut diperbarui. Beberapa kata "membuktikan" yang bernada kausal diganti "menunjukkan".
3. **Baris CLM-12 pada matriks klaim rusak.** Kolom "Article Section" berisi koma tanpa tanda kutip sehingga seluruh kolom bergeser satu posisi. Baris ditulis ulang dengan modul `csv`; kini semua baris memiliki jumlah kolom yang sama dengan header. Nomor subbab pada matriks juga diselaraskan dengan naskah (3.1–3.4).

## Catatan

- Naskah berada tepat di batas atas 15 halaman. Bila ada penambahan teks saat revisi, perlu pemangkasan agar tetap ≤ 15 halaman.
- Rendering akhir bergantung pada font Times New Roman yang terpasang. PDF diekspor dari Word di Windows 11 sehingga tata letaknya sudah final; membuka `.docx` di LibreOffice atau Google Docs bisa menggeser pemenggalan baris.
