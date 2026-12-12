# Audit Kualitas Bahasa Ilmiah dan Anti-AI Writing (`LANGUAGE_AUDIT.md`)

**Acuan Skill:** `.agents/skills/anti-ai-writing/SKILL.md` (`WRITE + AUDIT + ACADEMIC + TECHNICAL`) dan `.agents/skills/humanizer/SKILL.md`  
**Status Keseluruhan:** **LULUS (*CLEAR*)**

---

## 1. Ringkasan Penilaian Gaya Bahasa (`anti-ai-writing` Template)

- **Writing-quality assessment:** `clear`
- **AI-like pattern density:** `low` *(deskripsi pola tekstual sebagai alat bantu penyuntingan, bukan klaim maupun janji lolos pendeteksi AI)*

---

## 2. Pemeriksaan Kaidah Bahasa Indonesia Ilmiah, EYD V, dan Ketentuan *Jurnal KONSTELASI*

1. **Bebas Pembuka Klise & Frasa Panggung:** Kalimat pertama *Abstrak* dan `1. Pendahuluan` langsung masuk ke pokok persoalan putus studi pendidikan tinggi dan kebocoran waktu fitur; `0` kemunculan frasa *"Di era digital"*, *"Seiring perkembangan zaman"*, atau *"Tidak dapat dipungkiri"*.
2. **Verba Langsung & Bebas *Calque* Bahasa Inggris:** Frasa berbelit seperti *"melakukan pengujian terhadap"*, *"melakukan analisis terhadap"*, *"memainkan peran"*, *"yang mana"*, dan konstruksi kontras kosong *"bukan sekadar X, melainkan Y"* telah disaring otomatis (`0` kemunculan).
3. **Bebas *Em Dash* Dekoratif & Label Tebal Mekanis:** Badan prosa naskah memuat `0` tanda pisah panjang (`—`); hubungan antarklausa dinyatakan eksplisit melalui titik koma, koma, tanda kurung, atau kalimat terpisah.
4. **Konsistensi Koma Desimal & Cetak Miring Istilah Asing (P023 & P162):**
   - Seluruh angka desimal pada teks dan tabel Bahasa Indonesia diawali nol dan memakai koma desimal (`0,8219`, `0,1161`, `24,8`), sedangkan *Abstract* bahasa Inggris memakai titik desimal (`0.8219`, `0.1161`, `24.8`).
   - Istilah asing teknis (*dropout*, *temporal data leakage*, *right-censoring*, *bagging*, *boosting*, *early stopping*, *Average Precision*, *Brier Score*, *Nested Cross-Validation*) dicetak miring secara konsisten.
5. **Batas Kata Abstrak & Kata Kunci (P009–P012):**
   - `Abstrak` Bahasa Indonesia: `195` kata (`<= 200` kata, satu paragraf utuh), `5` kata kunci dipisahkan titik koma (`;`).
   - `Abstract` bahasa Inggris: `199` kata (`<= 200` kata, satu paragraf utuh), `5` *keywords* dipisahkan titik koma (`;`).
