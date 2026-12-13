# Audit Format Naskah (`FORMATTING_AUDIT.md`)

**Berkas Diperiksa:**
- `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` (`1.123.175` byte, SHA-256 `02a62de00c025d6997f4464f2153183296bede73be6f54aca796ff0936a24efb`)
- `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.pdf` (`1.030.370` byte, SHA-256 `a85a69b36f6ab8691f5eeaeffc9457c4b92764095e434ff2714fed2abfbe0add`)
- `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.md` (`61.825` byte, SHA-256 `e879037a2b8112c1e818325196cf1f92e8545ded04fd9ca6cb7b798ef709cae2`)
**Acuan:** `UAS/Template.docx` (*KONSTELASI: Konvergensi Teknologi dan Sistem Informasi*, Universitas Atma Jaya Yogyakarta)  
**Tanggal Audit:** 2026-12-13  
**Metode:** Inspeksi OpenXML (`python-docx`), ekspor PDF serta hitung halaman via Microsoft Word 16.0 COM (`export_pdf_word.ps1`), dan pemeriksaan visual seluruh `15` halaman PDF.

---

## 1. Hasil Pemeriksaan Templat Eksak

| No | Ketentuan *Template.docx* | Hasil Terukur pada `.docx` / `.pdf` | Status |
|---:|---|---|:---:|
| 1 | Kertas A4 & Margin `25,4 mm` (1 inci) semua sisi | `210,0 × 297,0 mm`; margin `25,4 / 25,4 / 25,4 / 25,4 mm` | **PASS** |
| 2 | Tata letak 1 kolom tanpa header, footer, atau nomor halaman | 1 kolom; header/footer kosong; `0` field `PAGE` | **PASS** |
| 3 | Jarak paragraf judul (`before 79,4 pt`, `after 28,4 pt`), 17 pt Times New Roman Bold | Terverifikasi programatis: `sb=79.4`, `sa=28.4`, 17 pt bold | **PASS** |
| 4 | Jarak paragraf setelah identitas penulis, afiliasi, e-mail, abstrak, dan kata kunci (`after 6,0 pt`) + `10 mm` sebelum `1. Pendahuluan` | Terverifikasi programatis: `DOCX_P1`..`P7 sa=6.0`, `DOCX_P8 sb=22.35` (`6,0 + 22,35 = 28,35 pt ≈ 10 mm`) | **PASS** |
| 5 | `Abstrak` & `Abstract` `<= 200` kata isi (`10 pt`), `<= 5` kata kunci | `196` kata isi ID / `198` kata isi EN; `5 / 5` kata kunci | **PASS** |
| 6 | Panjang naskah `10–15` halaman (Microsoft Word COM) | **`15` halaman** (batas atas valid; rujukan `[30]` tuntas rapi di dasar halaman 15) | **PASS** |
| 7 | Isi `11 pt` spasi tunggal *justified*, indentasi `5 mm`, pemisahan bab rapi | Seluruh blok judul + abstrak ID (`196` kata) + *Abstract* EN (`198` kata) + kata kunci mengisi penuh Halaman 1, sehingga `1. Pendahuluan` dimulai rapi di puncak Halaman 2 tanpa judul yatim (*orphan heading*); seluruh `15` halaman diperiksa visual (perbaikan *glitch* subskrip `~` pada Halaman 13 telah diverifikasi bersih) | **PASS** |
| 8 | Tabel 3 garis horizontal `0,5 pt` tanpa border vertikal; lebar `159,0 mm`; `Tabel 6` utuh | `7` tabel terformat rapi, `0` border vertikal, `Tabel 2/3/4/6/7` dimuat langsung dari CSV | **PASS** |
| 9 | Gambar berwarna `300 DPI` (`Gambar 1`–`Gambar 5`) terbaca jelas | `5` figur berwarna crisp (`132–138 mm`) tanpa tumpang tindih | **PASS** |
| 10 | Sitasi IEEE `[1]`..`[30]` menaik ketat (`>= 15` rujukan, `>= 80%` jurnal) | `30` rujukan (`27/30 = 90,0%` jurnal), urutan ketat PASS, sinkron 1-ke-1 dengan `references_verified.csv` & `references.bib` | **PASS** |

---

## 2. Catatan Rendering Lintas Aplikasi

Tata letak dan jumlah halaman **`15` halaman** di atas diverifikasi pada hasil ekspor resmi **Microsoft Word 16.0 COM di Windows 11**. Pengolah kata lain seperti LibreOffice Writer atau Google Docs memiliki metrik *kerning* font yang berbeda dan berpotensi menggeser pemenggalan baris menjadi 16 halaman; pagination identik lintas-perangkat lunak tidak diklaim.
