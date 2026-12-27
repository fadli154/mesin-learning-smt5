# Daftar Bukti yang Hilang atau Memerlukan Keputusan Pengguna (`MISSING_EVIDENCE.md`)

**Tanggal Audit:** 27 Desember 2026  
**Prinsip Integritas:** Tidak ada berkas, bukti editorial, lisensi, atau tanda tangan yang difabrikasi. Seluruh kekurangan dicatat eksplisit dengan status jujur (`NOT VERIFIED`, `NOT COMPLETED`, atau `BLOCKED`).

---

| No | Bukti / Artefak yang Hilang atau Belum Tersedia | Status | Alasan Dibutuhkan & Tindakan yang Diperlukan |
|---:|---|:---:|---|
| 1 | **Bukti Submission / Review / Acceptance / Publikasi OJS (*KONSTELASI* SINTA 4)** | `NOT COMPLETED` | Artikel saat ini berstatus autentik `Not submitted` (`Draf penelitian / belum disubmit`). Dibutuhkan bukti submission OJS resmi jika mahasiswa ingin mengajukan penilaian di atas batas maksimal B. Tidak boleh dibuat bukti palsu. |
| 2 | **URL Publik Repository GitHub** | `BLOCKED` | Folder `artefak-p16-github/` disiapkan lokal agar siap dipublikasikan, namun `git push` dan pembuatan remote repository dilarang tanpa persetujuan eksplisit mahasiswa. Tautan publik baru tersedia setelah mahasiswa melakukan push. |
| 3 | **Persetujuan & Tanda Tangan Akhir *Authorship* (termasuk Keputusan Pencantuman Dosen Pembimbing/Pengampu)** | `BLOCKED` | Ketentuan UAS mencantumkan identitas `Ahmad Tabrani` (UIN SMH Banten) hanya sesuai kontribusi akademik dan kesepakatan *authorship*. Keputusan akhir serta penandatanganan pernyataan kontribusi wajib dikonfirmasi langsung oleh mahasiswa. |
| 4 | **Keputusan Lisensi Repository Kode (`LICENSE`)** | `BLOCKED` | Sesuai ketentuan Fase 8, berkas `LICENSE` tidak dibuat dengan lisensi tertentu sebelum pemilik proyek memutuskan lisensi yang diinginkan (mis. MIT / Apache-2.0 / All Rights Reserved). |
| 5 | **Validasi Eksternal & *Temporal Holdout* (Data Kohort Kampus Indonesia / Kolom Tahun Angkatan)** | `NOT VERIFIED` | Dataset publik UCI `#697` berasal dari satu institusi di Portugal dan tidak memiliki kolom tahun angkatan (hanya 10 kombinasi indikator makroekonomi), sehingga generalisasi lintas waktu dan lintas negara belum dapat diverifikasi dari data saat ini. |
| 6 | **Naskah Penuh (*Full Text*) 22 dari 30 Rujukan Berbayar (termasuk Curbani *et al.*, 2026)** | `NOT VERIFIED` | 8 rujukan telah diverifikasi teks penuhnya (*Open Access*), sedangkan 22 rujukan berbayar baru diverifikasi metadata Crossref dan abstraknya (`ABSTRACT_REVIEWED`). Penulis disarankan meninjau naskah penuh lewat akses perpustakaan sebelum submission jurnal. |
| 7 | **Test Set Independen (*Blind Test*) yang Sepenuhnya Belum Pernah Diakses** | `NOT VERIFIED` | Partisi uji `n = 885` terbukti pernah dievaluasi pada Pertemuan 11–12 (termasuk kandidat awal `C = 0,3` pada P12). Tidak dapat dipulihkan secara retrospektif; diperlakukan jujur sebagai *historical held-out* deskriptif dan estimasi utama bertumpu pada resampling `Development Set`. |
