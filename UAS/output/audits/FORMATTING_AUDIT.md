# Audit Format Naskah (`FORMATTING_AUDIT.md`)

**Berkas diperiksa:** `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` (`1.117.436` byte, SHA-256 `aa06f8d5580e99384d47c7423761fda4d40cd103a052ab0ad9efba0d6e92708a`) dan `Artikel_Ilmiah_UAS_Final.pdf` (`1.088.242` byte, SHA-256 `73fbc668747776c656284203ae41d4fa5cac5f285c047780bc90e0c3c83be935`)  
**Acuan:** `UAS/Template.docx` (*KONSTELASI: Konvergensi Teknologi dan Sistem Informasi*, Universitas Atma Jaya Yogyakarta)  
**Tanggal audit:** 2026-12-12  
**Metode:** Pembacaan OpenXML menggunakan `python-docx 1.2.0` (`scripts/inspect_docx.py`), hitung halaman dan ekspor PDF melalui Microsoft Word 16.0 COM (`scripts/export_pdf_word.ps1`), serta inspeksi visual lengkap seluruh `15` halaman PDF hasil ekspor akhir.

## Hasil pemeriksaan

| No | Ketentuan template | Hasil terukur | Status |
|---:|---|---|:---:|
| 1 | Kertas A4 | `210,0 × 297,0 mm` | PASS |
| 2 | Margin 1 inci di semua sisi | `25,4 / 25,4 / 25,4 / 25,4 mm` | PASS |
| 3 | Satu kolom | `w:cols` tanpa atribut `num` (bawaan Word = 1 kolom) | PASS |
| 4 | Panjang naskah 10–15 halaman | `15` halaman (hitungan Word COM) | PASS (batas atas) |
| 5 | Tanpa header, footer, atau nomor halaman | Header dan footer kosong; `0` field `PAGE` | PASS |
| 6 | Judul 17 pt Times New Roman tebal, rata kiri | `17,0 pt`, bold, Times New Roman | PASS |
| 7 | Penulis tanpa titik setelah inisial (`F Hifziansyah*1`), afiliasi, e-mail, abstrak, kata kunci | Sesuai KONSTELASI P058; diverifikasi visual di halaman 1 | PASS |
| 8 | Abstrak dan Abstract ≤ 200 kata isi, ≤ 5 kata kunci | `196` kata isi ID / `200` kata isi EN; `5 / 5` kata kunci | PASS |
| 9 | `1. Pendahuluan` dimulai di halaman 1 dan tanpa subbab | Dimulai di halaman 1; tanpa subjudul di Pendahuluan | PASS |
| 10 | Isi 11 pt, spasi tunggal, rata kanan-kiri; indentasi 5 mm pada paragraf kedua dst. | Diterapkan konsisten oleh `format_para()` | PASS |
| 11 | Desimal koma pada teks berbahasa Indonesia | Teks dan tabel berbahasa Indonesia memakai koma; *Abstract* memakai titik | PASS |
| 12 | Tabel: judul di atas, tiga garis horizontal 0,5 pt, tanpa garis vertikal | `Tabel 1`–`Tabel 7` di dalam naskah; `0` border vertikal; `TBL2`, `TBL3`, `TBL4`, `TBL6`, `TBL7` dimuat langsung dari CSV oleh `refresh_tables_from_csv()` | PASS |
| 13 | Lebar tabel tidak melebihi area cetak (159,2 mm) | Ketujuh tabel berlebar `159,0 mm`; kolom `Status Bukti` `Tabel 6` muat 1 baris utuh | PASS |
| 14 | Gambar terpusat, label panel, keterangan di bawah gambar | `5` gambar berwarna beresolusi `300 DPI` (`Gambar 1`–`Gambar 5`, termasuk `Gambar 5` kalibrasi OOF & Top-10 prediktor `LogReg`) terbaca jelas tanpa tumpang tindih legenda | PASS |
| 15 | Sitasi IEEE berurutan kemunculan, ≥ 15 rujukan, ≥ 80% jurnal | `[1]`..`[25]` menaik ketat (`expected_1_to_25_match=True`), `22/25 = 88,0%` artikel jurnal | PASS |
| 16 | Tidak ada halaman kosong atau judul yatim di dasar halaman | Diverifikasi visual halaman 1–15 PDF (`Gambar 5` rapi di halaman 9, `Tabel 6` utuh, daftar pustaka bersih di halaman 15) | PASS |

## Catatan

- `9` tabel pendukung penuh tersimpan pada `UAS/output/tables/tabel01`–`tabel09` (dengan `tabel08` dan `tabel09` dirangkum visual melalui `Gambar 5` pada naskah agar total halaman tetap tepat pada batas `15` halaman).
- Tata letak final bergantung pada font Times New Roman di Windows/Word; membuka `.docx` pada perangkat lunak lain dapat menggeser pemenggalan halaman.
