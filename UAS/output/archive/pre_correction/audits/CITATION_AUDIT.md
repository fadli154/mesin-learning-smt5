# Audit Sitasi dan Daftar Pustaka (`CITATION_AUDIT.md`)

**Gaya Sitasi:** IEEE (`[1]` s.d. `[25]`, sesuai `UAS/Template.docx` P023, P038, P039)  
**Berkas Pendukung:** `UAS/output/references_verified.csv`, `UAS/output/references.bib`, `UAS/output/05_REFERENCE_AUDIT.md`  
**Status Keseluruhan:** **LULUS (*VERIFIED*)**

---

## 1. Pemeriksaan Integritas dan Format IEEE

1. **Verifikasi Eksistensi & DOI:** Seluruh `25` pustaka telah diverifikasi terhadap sumber penerbit primer / Crossref / DataCite (`24` pustaka memiliki DOI aktif terverifikasi dan `1` artikel *JMLR* `[24]` menggunakan URL resmi `jmlr.org/papers/v12/pedregosa11a.html`). Tidak terdapat referensi maupun DOI fiktif.
2. **Urutan Kemunculan Pertama (`[1]`..`[25]`):** Pemeriksaan terprogram (`verify_text_constraints()`) memastikan tanda sitasi di badan artikel muncul pertama kali dalam urutan menaik ketat `[1], [2], [3], ..., [25]`.
3. **Nol Referensi Yatim & Nol Sitasi Gantung:** Seluruh `25` entri pada bagian `Referensi` dirujuk di badan artikel, dan tidak ada nomor sitasi di luar `[1]`..`[25]`. Abstrak Bahasa Indonesia maupun *Abstract* bahasa Inggris bebas dari tanda sitasi sesuai aturan P009 dan P011.
4. **Kepatuhan Proporsi Jurnal & Kebaruan (P015 & P038):**
   - Jumlah referensi: `25` (melampaui batas minimal `15`).
   - Proporsi artikel jurnal *peer-reviewed*: `22 / 25` (**`88,0%`**, melampaui batas minimal `80%`).
   - Proporsi 10 tahun terakhir (`2017–2026`): `20 / 25` (**`80,0%`**, seluruhnya terbit `2019–2024`), ditambah `5` pustaka metodologis klasik yang esensial (`[12]` Breiman 2001, `[13]` Friedman 2001, `[19]` Saito & Rehmsmeier 2015, `[24]` Pedregosa *et al.* 2011, dan `[25]` Brown *et al.* 2001).
5. **Aturan *et al.* (> 6 Penulis, P039):** Pustaka dengan 6 penulis atau kurang ditulis lengkap seluruh namanya (`[6]` 6 penulis, `[16]` 6 penulis, `[20]` 6 penulis), sedangkan pustaka dengan lebih dari 6 penulis menggunakan *et al.* miring (`[9]` 9 penulis, `[21]` 10 penulis, `[24]` 16 penulis).
