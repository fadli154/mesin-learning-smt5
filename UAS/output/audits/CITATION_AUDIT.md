# Audit Sitasi dan Daftar Pustaka (`CITATION_AUDIT.md`)

**Gaya Sitasi:** IEEE (`[1]` s.d. `[25]`, sesuai `UAS/Template.docx` P023, P038, P039)  
**Berkas Pendukung:** `UAS/output/references_verified.csv`, `UAS/output/references.bib`, `UAS/output/05_REFERENCE_AUDIT.md`, `UAS/output/reference_audit.md`  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **PASS (dengan pengungkapan jujur tingkat verifikasi sumber)**

---

## 1. Pemeriksaan Integritas dan Format IEEE

1. **Verifikasi Eksistensi & DOI:** Seluruh `25` pustaka memiliki identitas bibliografis resmi yang terverifikasi pada metadata penerbit primer, Crossref, DataCite, atau halaman resmi jurnal (`24` pustaka ber-DOI aktif dan `[24]` *JMLR* memakai URL resmi `jmlr.org/papers/v12/pedregosa11a.html`). Tidak terdapat referensi maupun DOI rekaan.
2. **Transparansi Kedalaman Pembacaan (Metadata/Abstrak vs. Teks Penuh):** Sesuai prinsip integritas audit pada `05_REFERENCE_AUDIT.md`, hanya `[8]` (dataset UCI `#697`), `[23]` (UCI `#697`), dan `[24]` (Pedregosa *et al.*, dokumentasi *Scikit-learn*) yang dirujuk langsung bersama implementasi/dokumen sumber penuh, sedangkan `[1]`–`[22]` dan `[25]` diverifikasi pada tingkat metadata bibliografis dan abstrak penerbit sehingga tidak ada angka empiris eksternal dari teks penuh makalah pihak ketiga yang dikarang atau dikutip di luar cakupan abstrak/metodologi umum.
3. **Urutan Kemunculan Pertama (`[1]`..`[25]`):** Pemeriksaan terprogram (`verify_text_constraints()` dan pemindaian OpenXML `.docx`) mengonfirmasi tanda sitasi di badan artikel muncul pertama kali dalam urutan menaik ketat `[1], [2], ..., [25]`.
4. **Nol Referensi Yatim & Nol Sitasi Gantung:** Seluruh `25` entri pada bagian `Referensi` dirujuk di badan artikel, dan `Abstrak` maupun `Abstract` bebas dari nomor sitasi sesuai ketentuan P009 dan P011.
5. **Kepatuhan Proporsi Jurnal & Kebaruan (P015 & P038):**
   - Jumlah referensi: `25` (minimal templat `15`).
   - Proporsi artikel jurnal *peer-reviewed*: `22 / 25` (`88,0%`, minimal templat `80%`).
   - Proporsi 10 tahun terakhir (`2017–2026`): `20 / 25` (`80,0%`, terbit `2019–2024`), ditambah `5` pustaka metodologis klasik (`[12]` Breiman 2001, `[13]` Friedman 2001, `[19]` Saito & Rehmsmeier 2015, `[24]` Pedregosa *et al.* 2011, `[25]` Brown *et al.* 2001).
6. **Aturan *et al.* (`> 6` Penulis, P039):** Pustaka dengan `<= 6` penulis dicantumkan lengkap (`[6]`, `[16]`, `[20]`), sedangkan pustaka dengan `> 6` penulis menggunakan *et al.* miring (`[9]`, `[21]`, `[24]`).
