# Data Olahan (*Processed Data*)

Folder ini tidak menyimpan berkas matriks hasil *scaling* atau *one-hot encoding* secara statis sebelum validasi silang.

**Alasan Metodologis (Pencegahan *Data Leakage*):**
Seluruh transformasi yang mempelajari statistik data (`SimpleImputer`, `StandardScaler`, dan `OneHotEncoder`) ditempatkan di dalam `sklearn.pipeline.Pipeline` (`ColumnTransformer`) dan dipelajari **secara dinamis hanya pada bagian pelatihan tiap *fold* *cross-validation*** (serta sekali pada *Development Set* ketika mengunci model akhir). Dengan cara ini, statistik data validasi dan data *test* tidak pernah bocor ke parameter transformasi.

Definisi skema fitur (`28` fitur akhir Semester Pertama) serta audit ketersediaan informasi tiap kolom tercatat di [`data/data_dictionary.csv`](../data_dictionary.csv) dan [`src/config.py`](../../src/config.py).
