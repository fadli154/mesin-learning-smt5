# Audit Spesifikasi Template Rumah Jurnal (`03_TEMPLATE_STYLE_AUDIT.md`)

**Berkas Template Sumber:** `UAS/Template.docx` (`214.296` byte, tidak dimodifikasi)  
**Rumah Jurnal Target:** **KONSTELASI: Konvergensi Teknologi dan Sistem Informasi**  
**Penerbit & Akreditasi:** Program Studi Sistem Informasi, Universitas Atma Jaya Yogyakarta | **SINTA 4** (ID SINTA: `11794`, P-ISSN: `2776-3102`, E-ISSN: `2776-3374`)  
**Tanggal Audit:** 2026-12-12

---

## 1. Pengaturan Halaman (*Page Setup*)

Hasil ekstraksi langsung dari `word/document.xml` (`w:sectPr`) dan aturan tertulis pada badan `Template.docx`:

| Komponen | Nilai di XML `Template.docx` | Ketentuan Tertulis di `Template.docx` | Keputusan Penerapan pada Naskah Final |
|---|---|---|---|
| **Ukuran Kertas** | `w=12240, h=15840` twips (*US Letter*) | **P018:** *"Ukuran kertas yang digunakan adalah A4."* | Diatur ke **A4** (`210 mm x 297 mm` = `11906 x 16838` twips) mengikuti instruksi eksplisit P018. |
| **Margin Halaman** | Atas `1440`, Bawah `1440`, Kiri `1440`, Kanan `1440` twips (`25,4 mm` / `1 inci`); Header `720`, Footer `720` twips | Mengikuti margin bawaan template (`25,4 mm` di keempat sisi) | Dipertahankan **`25,4 mm` (`1440` twips)** di seluruh sisi. |
| **Orientasi & Kolom** | *Portrait*, **1 kolom** (`cols space="720"` tanpa pembagian dua kolom) | Tata letak satu kolom penuh dengan blok identitas & abstrak menjorok `25 mm` | **Portrait, 1 kolom** sesuai template asli. |
| **Panjang Naskah** | — | **P019:** *"Panjang naskah harus 10-15 halaman."* | Ditargetkan dan diverifikasi melalui *render* Microsoft Word 16.0 tepat di rentang **11–14 halaman**. |
| **Header, Footer, & Nomor Halaman** | `header1.xml` memuat contoh placeholder *KONSTELASI Vol.XX*; `footer1.xml` memuat nomor halaman | **P021:** *"Tidak perlu menambahkan header, footer, dan nomor halaman pada naskah karena akan ditambahkan pada saat proses produksi Jurnal Konstelasi."* | Header, footer, dan nomor halaman dikosongkan/dibersihkan dari naskah pengumpulan sesuai perintah tegas **P021**. |

---

## 2. Tipografi dan Blok Identitas Awal

| Elemen | Font & Ukuran | Gaya & Perataan | Indentasi & Spasi | Rujukan Template |
|---|---|---|---|---|
| **Judul Artikel** | `Times New Roman`, **17 pt** (`sz=34`) | **Bold**, Rata Kiri (*Left-aligned*, tidak *justified*) | Indentasi `0`; Ruang atas **`28 mm`** (`1588` twips / `~79,4 pt`), ruang bawah **`10 mm`** (`568` twips / `~28,4 pt`), spasi baris `1,15` (`line=276`) | P001, P056 |
| **Nama Penulis** | `Times New Roman`, **11 pt** | **Bold** (contoh P063) atau Reguler dengan superscript afiliasi `*1` tanpa titik pada inisial: **`F Hifziansyah*1`** | Indentasi kiri **`25 mm`** (`1417` twips), `after=6 pt` (`120` twips), spasi `1,0` | P002, P058, P060, P063 |
| **Afiliasi Penulis** | `Times New Roman`, **11 pt** | Reguler, diawali superscript `1` tanpa spasi, lengkap hingga negara | Indentasi kiri **`25 mm`** (`1417` twips), *justified*, `after=6 pt` | P003, P060 |
| **E-mail Korespondensi** | `Times New Roman`, **11 pt** | Reguler (`E-mail: 241730042.fadlihifziansyah@uinbanten.ac.id*1`) | Indentasi kiri **`25 mm`** (`1417` twips), rata kiri, `after=12 pt` | P007 |
| **Abstrak (Indonesia)** | `Times New Roman`, **10 pt** (`sz=20`) | Label **`Abstrak.`** **Bold**, isi Reguler, *Justified*, **1 paragraf <= 200 kata**, tanpa sitasi/nomor tabel/nomor gambar/rumus | Indentasi kiri **`25 mm`** (`1417` twips), spasi `1,0`, `after=6 pt` | P009 |
| **Kata Kunci (Indonesia)** | `Times New Roman`, **10 pt** (`sz=20`) | Label **`Kata kunci:`** **Bold**, isi Reguler, **maksimal 5 kata/frasa**, dipisah titik koma (`;`) | Indentasi kiri **`25 mm`** (`1417` twips), spasi `1,0`, `after=6 pt` | P010 |
| **Abstract (Inggris)** | `Times New Roman`, **10 pt** (`sz=20`) | Label **`Abstract.`** **Bold Italic**, isi *Italic*, *Justified*, **1 paragraf <= 200 kata** | Indentasi kiri **`25 mm`** (`1417` twips), spasi `1,0`, `after=6 pt` | P011 |
| **Keywords (Inggris)** | `Times New Roman`, **10 pt** (`sz=20`) | Label **`Keywords:`** **Bold Italic**, isi *Italic*, **maksimal 5 frasa**, dipisah titik koma (`;`) | Indentasi kiri **`25 mm`** (`1417` twips), diikuti ruang **`10 mm`** (`567` twips) sebelum `1. Pendahuluan` pada halaman yang sama | P011, P012 |

---

## 3. Struktur Bab, Heading, dan Paragraf Isi

1. **Sistematika Wajib (P015 & P023):**
   - `1. Pendahuluan` — **tanpa subjudul** (P023: *"Pendahuluan berisi tentang latar belakang dan rumusan masalah, manfaat penelitian, dan kajian literatur/teori tanpa menggunakan subjudul."*).
   - `2. Metode` — boleh memakai subbab bernomor (`2.1`, `2.2`, dst.).
   - `3. Hasil dan Pembahasan` — boleh memakai subbab bernomor (`3.1`, `3.2`, dst., P029).
   - `4. Kesimpulan` — menjawab tujuan di Pendahuluan serta prospek pengembangan/studi lanjutan (P032).
   - `Referensi` — judul bagian tanpa nomor bab (mengikuti P037 & P041).
2. **Hierarki Heading (Tabel 2 & P077–P080):**
   - **Section (`1. Pendahuluan`, `2. Metode`, ...):** `11 pt Times New Roman Bold`, rata kiri, `before = 12 pt` (`1 line space`), `after = 0 pt`, `keep_with_next = True`.
   - **Subsection (`2.1. ...` / `2.1 ...`):** `11 pt Times New Roman Italic` (sesuai Tabel 2: *11 point Times Italic*), rata kiri, `before = 12 pt`, `after = 0 pt`, `keep_with_next = True`.
   - **Subsubsection (`2.3.1. Judul.`):** `11 pt Times New Roman Italic`, diakhiri tanda titik dan langsung disambung teks dalam paragraf yang sama.
3. **Paragraf Isi & Konvensi Bahasa/Angka (P017, P020, P023, P068–P071, P162):**
   - `11 pt Times New Roman`, spasi tunggal (`line_spacing = 1.0`), *justified*, `space_before = 0 pt`, `space_after = 0 pt`.
   - **Aturan Indentasi Paragraf Pertama vs. Berikutnya (P020 & P071):** Paragraf pertama tepat setelah heading *section* atau *subsection* **tidak menjorok** (`first_line_indent = 0 mm`). Seluruh paragraf kedua dan seterusnya dalam bagian yang sama **menjorok `5 mm`** (`284` twips).
   - Istilah bahasa asing dicetak *miring* (*italic*, P023).
   - Pecahan desimal selalu diawali nol dan menggunakan **koma desimal** (`0,8219`, P162) pada teks Bahasa Indonesia.

---

## 4. Tabel, Gambar, Persamaan, dan Sitasi IEEE

1. **Tabel (P108–P127):**
   - Dirujuk di dalam paragraf dengan nomornya (`tabel 1` / `Tabel 1`, bukan `tab. 1`).
   - *Caption* diletakkan **di atas tabel** (`Tabel 1. Judul tabel...`), ukuran `10–11 pt Times New Roman` (kata **`Tabel N.`** dicetak tebal sebagaimana contoh Tabel 2–6 di `Template.docx`).
   - **Garis Tabel Tiga Garis Horizontal (*Three-Line Booktabs*, P117):** Hanya **garis horizontal atas tabel**, **garis horizontal pemisah header dengan isi**, dan **garis horizontal bawah tabel** dengan ketebalan **`0,5 pt`** (`sz="4"` dalam satuan seperdelapan poin OpenXML), **tanpa garis vertikal** dan tanpa garis horizontal antarbaris data.
   - Ukuran font isi tabel dapat dikurangi secara proporsional (`9–10 pt Times New Roman`) agar seluruh kolom muat rapi di dalam lebar area cetak A4 (`159,2 mm`), dengan `cantSplit` pada baris dan `tblHeader` pada baris judul kolom.
   - Catatan tabel diletakkan pada baris paling bawah yang digabung (*merged single cell*) berukuran `10 pt Times New Roman` menggunakan superskrip huruf (`a`, `b`, `c`).
2. **Gambar (P085–P106):**
   - Diposisikan di tengah (*centered*), resolusi tinggi (`300 DPI`), ketebalan garis > `0,25 pt`, kontras tetap terbaca jelas jika dicetak hitam-putih (P096), dan subpanel diberi label `(a)`, `(b)`, `(c)` (P106).
   - *Caption* diletakkan **di bawah gambar** dengan jarak `6 pt` (`Gambar 1. ...`), dirujuk dalam teks sebagai `gambar 1` / `Gambar 1` (bukan `gbr. 1`).
3. **Persamaan Matematika (P128–P166):**
   - Diposisikan di tengah dengan nomor rumus dalam tanda kurung `(1)`, `(2)` rata kanan menggunakan tab stop kanan pada lebar teks (`159,2 mm`), dirujuk dalam teks sebagai `persamaan (1)`.
4. **Gaya Sitasi & Daftar Pustaka (P023, P038–P048):**
   - **Gaya IEEE** bernomor urut kemunculan di dalam teks: `[1]`, `[2]`, `[3]` (tanpa menulis *"Ref [3]"* di tengah kalimat).
   - Minimal **15 referensi**, minimal **80% dari jurnal ilmiah**, dan diutamakan terbitan **10 tahun terakhir (2016–2026)** kecuali pustaka metodologis klasik yang esensial.
   - Format entri daftar pustaka mengikuti penomoran `[1]` dengan *hanging indent* `10 mm` (`567` twips), *justified*, `Times New Roman` (`10 pt`), `space_after = 2,5 pt` (`50` twips).
