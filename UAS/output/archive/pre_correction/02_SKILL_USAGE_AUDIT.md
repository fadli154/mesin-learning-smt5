# Audit Inventarisasi dan Penerapan Skill (`02_SKILL_USAGE_AUDIT.md`)

**Proyek:** Penyusunan Artikel Ilmiah UAS Pembelajaran Mesin  
**Target Jurnal:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (SINTA 4, P-ISSN `2776-3102`, E-ISSN `2776-3374`, Universitas Atma Jaya Yogyakarta)  
**Tanggal Audit:** 2026-12-12

---

## 1. Inventarisasi Skill di Lingkungan Proyek & Sistem

Pemeriksaan dilakukan terhadap `.agents/skills/`, pusat pengetahuan lokal `Skill Advisor` (`C:\fadli\Antigravity-Skill-Brain`), serta plugin sistem yang terpasang di Antigravity:

| No | Nama Skill / Resep | Lokasi Berkas Instruksi | Status | Relevansi terhadap Artikel Ilmiah UAS |
|---:|---|---|---|---|
| 1 | **`anti-ai-writing`** | `.agents/skills/anti-ai-writing/SKILL.md` beserta `references/academic-writing.md`, `references/technical-writing.md`, `references/pattern-catalog.md`, `references/sources-and-provenance.md`, dan `CHATGPT-INSTRUCTIONS.md` | **Wajib & Digunakan** | Pengendalian mutu penulisan ilmiah Bahasa Indonesia & Inggris (*Abstract*), pemisahan fakta teramati vs. interpretasi, serta penyaringan 50 pola klise tanpa mengubah angka maupun istilah teknis ML. |
| 2 | **`humanizer`** | `.agents/skills/humanizer/SKILL.md` | **Wajib & Digunakan** | Pemeriksaan struktural kalimat (*not-X-but-Y*, penutup satu baris dramatis, triade paksaan, tanda pisah berlebih, pembuka panggung, label tebal dekoratif) dengan menjaga register akademik formal. |
| 3 | **`skill-advisor` & Resep `Academic-Scientific-Writing`** | `C:\Users\Fadli\.gemini\config\skills\skill-advisor\SKILL.md` & `C:\fadli\Antigravity-Skill-Brain\Vault_Skill_Brain\04-Recipes\Academic-Scientific-Writing.md` | **Wajib & Digunakan** | Menetapkan alur 6 tahap penulisan ilmiah terverifikasi: penguncian ruang lingkup, pencarian & sintesis literatur per tema, penulisan draf *evidence-first*, audit pola klise, revisi manusiawi, dan verifikasi sitasi. |
| 4 | **`literature-search-openalex`** | `C:\Users\Fadli\.gemini\config\plugins\scientific-literature\skills\literature_search_openalex\SKILL.md` | **Digunakan** | Pencarian dan resolusi metadata artikel jurnal primer (penulis, tahun, nama jurnal, volume, nomor, halaman, dan DOI asli) melalui CLI resmi `openalex_cli.py` menggunakan `uv`. |
| 5 | **`citation-checker` & `citation-check-viewer`** | `C:\Users\Fadli\.gemini\config\plugins\scientific-literature\skills\citation_checker\SKILL.md` & `citation_check_viewer/SKILL.md` | **Digunakan** | Pemeriksaan eksistensi metadata daftar pustaka terhadap CrossRef dan OpenAlex guna memastikan nol referensi fiktif, nol DOI keliru, dan nol referensi yatim. |
| 6 | **`uv`** | `C:\Users\Fadli\.gemini\config\plugins\scientific-literature\skills\uv\SKILL.md` | **Digunakan** | Prasyarat eksekusi skrip PEP 723 pada `scientific-literature` (`uv 0.13.0` terverifikasi aktif). |
| 7 | `project-rules-gate`, `flutter-*`, `vercel-react-*`, `supabase-*`, `artemis`, `ui-ux-pro-max` | `.agents/skills/` & `C:\Users\Fadli\.gemini\config\skills\` | Tidak Digunakan | Spesifik untuk pengembangan aplikasi mobile/web/database sehingga tidak relevan untuk penulisan artikel ilmiah eksperimen *machine learning*. |

---

## 2. Urutan Integrasi Skill (Tanpa Mengubah Fakta Ilmiah)

Sesuai urutan metodologis yang ditetapkan, seluruh skill dijalankan secara berlapis dengan aturan bahwa tahap penyuntingan bahasa dilarang menyentuh angka, konfigurasi model, pembagian data, maupun makna ilmiah:

1. **Audit Riset & Eksperimen (`Academic-Scientific-Writing` Tahap 1):** Mengaudit seluruh artefak `Pertemuan 11` hingga `Pertemuan 14`, memvalidasi kesesuaian judul kerja terhadap eksperimen ansambel pohon, dan menjalankan eksperimen ekstensi non-destruktif (`RandomForestClassifier` dan `GradientBoostingClassifier` dengan Nested CV) di `UAS/output/experiments/`.
2. **Pencarian & Verifikasi Literatur (`literature-search-openalex`):** Mengumpulkan dan memverifikasi >=15 referensi ilmiah primer (mayoritas jurnal peer-reviewed 10 tahun terakhir ditambah rujukan metodologis fundamental) beserta DOI resminya.
3. **Penyusunan Naskah Berbasis Bukti (`anti-ai-writing` mode `WRITE + ACADEMIC + TECHNICAL`):** Menulis setiap bagian sesuai sistematika wajib *Jurnal KONSTELASI* (`1. Pendahuluan` tanpa subjudul yang mengintegrasikan sintesis literatur, `2. Metode`, `3. Hasil dan Pembahasan`, `4. Kesimpulan`, dan `Referensi` bergaya IEEE `[1]`).
4. **Penyuntingan Kaidah Ilmiah & Bahasa Indonesia (`anti-ai-writing` mode `AUDIT + REWRITE`):**
   - Menghapus nominalisasi berbelit (*"melakukan pengujian terhadap"* -> *"menguji"*, *"melakukan analisis terhadap"* -> *"menganalisis"*).
   - Menghindari *calque* bahasa Inggris (*"di mana"*, *"yang mana"*, *"memainkan peran krusial"*).
   - Menjaga konsistensi koma desimal Bahasa Indonesia (`0,8219`) pada badan naskah dan titik desimal (`0.8219`) pada *Abstract* bahasa Inggris sesuai aturan *Template.docx* P162.
   - Memisahkan pengamatan empiris (*observed facts*) dari penafsiran (*interpretation*) tanpa klaim kausalitas maupun klaim signifikansi statistik yang tidak diuji.
5. **Pembersihan Pola Struktural (`humanizer`):**
   - Menghapus kontras kosong (*"bukan sekadar X, melainkan Y"*), kalimat penutup satu baris yang mengulang isi paragraf, pembuka klise (*"Di era digital..."*), triade retoris tanpa fungsi informasi, serta tanda pisah panjang (*em dash* `—`) di dalam prosa.
   - Mempertahankan istilah teknis baku (*Average Precision*, *Brier Score*, *Nested Cross-Validation*, *right-censoring*, *temporal leakage*) dengan cetak miring sesuai ketentuan *Jurnal KONSTELASI* P023.
6. **Audit Sitasi & Keterlacakan Klaim (`citation-checker` + Matriks Bukti):** Memverifikasi silang setiap nomor sitasi IEEE `[1]`..`[N]` terhadap `references_verified.csv` dan setiap angka empiris terhadap `04_CLAIM_EVIDENCE_MATRIX.csv`.
