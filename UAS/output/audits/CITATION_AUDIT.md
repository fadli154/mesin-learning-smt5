# Audit Sitasi dan Daftar Pustaka (`CITATION_AUDIT.md`)

**Gaya Sitasi:** IEEE (`[1]` s.d. `[25]`, sesuai `UAS/Template.docx` P023, P038, P039)  
**Berkas Pendukung:** `UAS/output/references_verified.csv`, `UAS/output/references.bib`, `UAS/output/05_REFERENCE_AUDIT.md` (tabel klasifikasi verifikasi 25 rujukan), `UAS/output/reference_audit.md`  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **PASS (transparansi klasifikasi verifikasi per rujukan terdokumentasi)**

---

## 1. Pemeriksaan Integritas dan Format IEEE

1. **Verifikasi Eksistensi & DOI:** Seluruh `25` pustaka memiliki identitas bibliografis resmi terverifikasi (`24` ber-DOI aktif Crossref/DataCite/Zenodo dan `[24]` memakai URL resmi `jmlr.org/papers/v12/pedregosa11a.html`). Zero referensi atau DOI rekaan.
2. **Klasifikasi Transparan Verifikasi (`05_REFERENCE_AUDIT.md` Bagian 3):**
   - `Full text / sumber penuh diverifikasi`: `3` rujukan (`[8]`, `[23]`, `[24]`) melalui dataset lokal UCI `#697` dan API `scikit-learn 1.9.1`.
   - `Metadata verified` & `Abstract reviewed` (teks penuh pihak ketiga/berbayar tidak diunduh penuh): `22` rujukan (`[1]`–`[7]`, `[9]`–`[22]`, `[25]`), seluruh klaim naskah dibatasi pada cakupan abstrak/metode umum dan tidak mengutip angka eksperimen terperinci di luar abstrak tanpa dasar.
3. **Urutan Kemunculan Pertama (`[1]`..`[25]`):** Pemeriksaan terprogram (`verify_text_constraints()` dan pemindaian OpenXML `.docx`) mengonfirmasi urutan menaik ketat `[1]`..`[25]`, `0` yatim, `0` gantung, dan `0` sitasi di dalam `Abstrak`/`Abstract`.
4. **Kepatuhan Proporsi Jurnal & Kebaruan:** `22 / 25` (**`88,0%`**) artikel jurnal (*>= 80%*), `20 / 25` (**`80,0%`**) terbit `2019–2024`, serta aturan *et al.* miring diterapkan hanya untuk `> 6` penulis (`[9]`, `[21]`, `[24]`).
