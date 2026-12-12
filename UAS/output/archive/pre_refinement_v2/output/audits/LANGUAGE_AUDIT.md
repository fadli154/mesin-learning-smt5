# Audit Kualitas Bahasa Ilmiah dan Anti-AI Writing (`LANGUAGE_AUDIT.md`)

**Acuan Skill:** `.agents/skills/anti-ai-writing/SKILL.md` dan `.agents/skills/humanizer/SKILL.md`  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **PASS (*CLEAR*)**

---

## 1. Ringkasan Penilaian Gaya Bahasa

- **Writing-quality assessment:** `clear`
- **AI-like pattern density:** `low` *(audit pola tekstual untuk meningkatkan kejelasan ilmiah dan ketelitian klaim, bukan klaim lolos pendeteksi otomatis)*

---

## 2. Pemeriksaan Kaidah Bahasa Indonesia Ilmiah, EYD V, dan Ketentuan *Jurnal KONSTELASI*

1. **Bebas Pembuka Klise & Frasa Panggung:** Kalimat pertama *Abstrak* dan `1. Pendahuluan` langsung masuk ke pokok persoalan putus studi pendidikan tinggi dan kebocoran waktu fitur; `0` kemunculan frasa klise pembuka (*"Di era digital"*, *"Seiring perkembangan zaman"*, *"Tidak dapat dipungkiri"*).
2. **Verba Langsung & Bebas Kontras Kosong:** Pola kalimat *"bukan sekadar X, melainkan Y"*, pengisi berbelit (*"melakukan analisis terhadap"*, *"memainkan peran"*), dan klaim kausal tanpa desain kausal (mis. penggunaan kata *"membuktikan"* atas analisis sensitivitas observasional) telah dibersihkan.
3. **Bebas *Em Dash* Dekoratif & Pemisahan Fakta vs. Interpretasi:** Badan prosa naskah (`Artikel_Ilmiah_UAS_Final.docx`) tidak menggunakan *em dash* dekoratif; interpretasi statistik dibedakan tegas dari fakta angka eksperimen (mis. ketiadaan klaim signifikansi statistik untuk selisih `+0,0008` pada *5-Fold CV*).
4. **Konsistensi Koma Desimal & Cetak Miring Istilah Asing (P023 & P162):**
   - Seluruh angka desimal pada teks dan tabel berbahasa Indonesia memakai koma desimal (`0,8219`, `0,1198`, `0,1238`, `22,2`), sedangkan *Abstract* berbahasa Inggris memakai titik desimal (`0.8219`, `0.1198`).
   - Istilah asing teknis (*dropout*, *temporal data leakage*, *right-censoring*, *bagging*, *boosting*, *early stopping*, *Average Precision*, *Brier Score*, *Nested Cross-Validation*) dicetak miring konsisten.
5. **Batas Kata Abstrak & Kata Kunci (P009–P012, Terukur Langsung pada `.docx`):**
   - `Abstrak` (ID): `196` kata isi (total `197` token termasuk label `Abstrak.`, `<= 200` kata), `5` kata kunci dipisahkan titik koma (`;`).
   - `Abstract` (EN): `200` kata isi (total `201` token termasuk label `Abstract.`, `<= 200` kata), `5` *keywords* dipisahkan titik koma (`;`).
