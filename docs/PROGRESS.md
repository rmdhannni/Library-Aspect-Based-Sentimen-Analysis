# Progres Pengerjaan Proyek Akhir

Dokumen ini merangkum apa yang sudah dikerjakan pada library `absa-library`,
kondisi verifikasinya, keterbatasan yang masih terbuka, dan rencana lanjut.
Angka pada dokumen ini diverifikasi ulang pada 3 Desember 2026.

| Item | Nilai |
|---|---|
| Nama paket | `absa-library` (import: `absa_library`) |
| Versi terakhir | `0.1.0` |
| Commit terakhir | `724f39c` (25 November 2026) |
| Tag | `v0.1.0` |
| Lisensi kode | MIT |
| Fokus penelitian | Library, bukan model baru |

---

## 1. Ringkasan

Library ABSA untuk teks Bahasa Indonesia informal sudah berjalan penuh untuk
tiga engine: rule-based, Naive Bayes, dan SVM. Engine IndoBERT baru berupa
kerangka tanpa checkpoint terlatih. Paket menyediakan satu antarmuka
`AspectAnalyzer` dengan engine yang dapat diganti saat runtime, ekstraksi aspek
open-domain, preprocessing bahasa Indonesia, evaluasi, dan persistensi model.

Verifikasi terakhir: 294 unit test lulus, coverage 97,22%, `ruff check` bersih,
dan `python -m build` menghasilkan wheel yang lolos `twine check`.

Progres terhadap rencana PRD diperkirakan 60–65% menuju target 80% untuk sidang
progress. Bagian library sudah selesai; bagian pembuktian (gold set dan
evaluasi tiga engine) belum dimulai.

---

## 2. Posisi Penelitian dan Lingkup

Model ABSA **tidak dibangun dari nol**. Ini keputusan desain, bukan kekurangan,
dan konsisten dengan PRD:

- `OQ-6` di PRD menyatakan library menyediakan model pretrained bawaan untuk
  NB/SVM dan tetap mendukung `fit()`.
- `FR-ML-06` menetapkan implementasi berbasis `scikit-learn`
  (`ComplementNB`, `LinearSVC`), bukan implementasi penggolong sendiri.
- `FR-BERT-*` memakai `transformers` (`AutoModelForSequenceClassification`),
  bukan arsitektur yang ditulis ulang.

Kontribusi penelitian berada pada lapisan rekayasa perangkat lunak:

1. API seragam multi-engine (`AspectAnalyzer`, `BaseEngine`, registry).
2. Preprocessing Bahasa Indonesia: normalisasi slang, reduksi karakter
   berulang, Damerau-Levenshtein, stop word yang aman terhadap negasi.
3. Ekstraksi aspek open-domain dan segmentasi klausa.
4. Persistensi model, evaluasi terstandar, dan penanganan error informatif.

Model statistik berfungsi sebagai komponen yang dipasang ke dalam library.
Klaim penelitian adalah "library yang mengorkestrasi beberapa engine ABSA",
bukan "model ABSA baru".

---

## 3. Arsitektur

```
AspectAnalyzer (facade)
 ├── TextPreprocessor        preprocessing.py
 ├── AspectExtractor         aspects.py
 ├── Engine (registry)       engines/
 │    ├── RuleBasedEngine    engines/rule_based.py
 │    ├── NaiveBayesEngine   engines/naive_bayes.py
 │    ├── SVMEngine          engines/svm.py
 │    └── IndoBERTEngine     engines/indobert.py
 ├── Evaluator               evaluator.py
 ├── ModelManager            model_manager.py
 └── Resource loader         resources.py
```

| Modul | Tanggung jawab |
|---|---|
| `analyzer.py` | Facade `AspectAnalyzer`: `analyze`, `fit`, `evaluate`, `compare_engines`, `save`, `load`, `set_engine` |
| `preprocessing.py` | Cleaning, case folding, reduksi karakter, normalisasi slang, Damerau-Levenshtein, stop word aman negasi |
| `aspects.py` | Ekstraksi aspek otomatis, mode kamus, mode `None`, segmentasi klausa |
| `lexicon.py` | Leksikon sentimen, negasi, intensifier, kosakata aspek |
| `engines/base.py` | Kontrak `BaseEngine` dan format keluaran seragam |
| `engines/sklearn_base.py` | TF-IDF, training, prediksi, simpan/muat, pemuatan model pretrained |
| `engines/rule_based.py` | Skor leksikon, negasi, intensifier, jarak aspek |
| `engines/naive_bayes.py` | `ComplementNB(alpha=0.3)` |
| `engines/svm.py` | `LinearSVC` + `CalibratedClassifierCV(cv=3, method="sigmoid")` |
| `engines/indobert.py` | Kerangka sentence pair, lazy loading, safe state |
| `model_manager.py` | Pemuatan tokenizer/model, device, unload, save/load |
| `evaluator.py` | Akurasi, presisi, recall, F1 macro, confusion matrix, laporan |
| `resources.py` | Pemuatan package data dengan cache |
| `types.py`, `exceptions.py`, `logger.py` | Tipe data, hierarki `AbsaError`, logger |

---

## 4. Status terhadap Fase PRD

PRD memakai fase `M0`–`M10` (bagian 16), bukan `T1`–`T7`. Label `T1`–`T7`
adalah penanda kerja internal pada `TODO.md`.

| Fase | Kegiatan | Status | Catatan |
|---|---|---|---|
| M0 | Requirement | Selesai | `PRD.md` v1.0, sebagian Open Questions masih terbuka |
| M1 | Setup dan desain | Selesai | Struktur paket, `pyproject.toml`, skeleton, exception, logger |
| M2 | Data | Sebagian | Data mentah tersedia dan dipakai; gold set berlabel belum ada |
| M3 | Preprocessing | Selesai | Semua `FR-PRE-01`–`14` terimplementasi dan teruji |
| M4 | Engine klasik | Selesai | Rule-based, NB, SVM berfungsi, model pretrained dibundel |
| M5 | IndoBERT | Kerangka | Train/predict/save/load ada, diuji dengan backend palsu; belum ada checkpoint |
| M6 | Facade dan utility | Selesai | `AspectAnalyzer`, `Evaluator`, logger, validasi |
| M7 | Testing | Selesai | 294 test, coverage 97,22%; target PRD >80% terlampaui |
| M8 | Eksperimen Bab 4 | Belum | Baru metrik level kalimat dari model pretrained |
| M9 | Packaging dan rilis | Sebagian | Build dan `twine check` lulus; belum publish PyPI |
| M10 | Penulisan buku | Berjalan | BAB 4 menunggu hasil M8 |

Pemetaan penanda kerja internal ke fase PRD:

| T | Isi | Fase | Requirement terkait |
|---|---|---|---|
| T1 | Skeleton paket, `pyproject.toml`, exception, logger, resources, types | M1 | FR-ERR-01 |
| T2 | Preprocessing lengkap | M3 | FR-PRE-01–14 |
| T3 | Ekstraksi aspek dan segmentasi klausa | M2/M6 | FR-ASP-01–07 |
| T4 | Rule-based | M4 | FR-RB-01–06, FR-ENG-01–05 |
| T5 | Naive Bayes, SVM, registry, model pretrained | M4 | FR-ML-01–06 |
| T6 | IndoBERT dan `ModelManager` | M5 | FR-BERT-01 dan seterusnya |
| T7 | Analyzer, evaluator, persistensi, validasi | M6 | FR-API-01, FR-EVA-01 |

---

## 5. Fitur yang Sudah Selesai

### 5.1 Preprocessing

- Cleaning tanda baca, simbol, dan angka.
- Case folding dan tokenisasi.
- Reduksi karakter berulang (`bagusssss` menjadi `bagus`).
- Normalisasi slang berbasis kamus 4.697 entri, ditambah dukungan
  `custom_slang`.
- Koreksi ejaan Damerau-Levenshtein dengan ambang jarak dan pembatasan kamus.
- Penghapusan stop word dengan pengecualian kata negasi (`tidak`, `bukan`,
  `belum`, `jangan`, `kurang`, dan sejenisnya).
- Setiap tahap dapat diaktifkan atau dinonaktifkan lewat konfigurasi.

### 5.2 Ekstraksi aspek

- Mode `aspects="auto"`: aspek ditemukan dari kata benda di sekitar kata opini.
- Mode kamus: pengguna memberi `aspects={"Harga": ["harga", "mahal"], ...}`.
- Mode `aspects=None`: sentimen level kalimat dengan `aspect="UMUM"`.
- Segmentasi klausa agar sentimen campuran dipisah per segmen.

### 5.3 Engine

| Engine | Implementasi | Model pretrained | Butuh training |
|---|---|---|---|
| `rule-based` | Leksikon + negasi + intensifier + jarak aspek | Tidak | Tidak |
| `naive-bayes` | TF-IDF unigram+bigram + `ComplementNB` | Ya | Tidak (opsional) |
| `svm` | TF-IDF + `LinearSVC` terkalibrasi | Ya | Tidak (opsional) |
| `indobert` | Sentence pair, lazy loading | Belum | Ya |

Model NB/SVM dimuat lazy saat prediksi pertama. Bila model tidak tersedia,
error informatif dilempar, bukan crash.

### 5.4 Facade, evaluasi, dan persistensi

- `analyze` menerima satu string atau daftar string, keluaran `list[dict]` atau
  `DataFrame`.
- Validasi input: `None`, angka, string kosong, hanya simbol, teks lebih dari
  10.000 karakter, dan batch lebih dari 1.000 teks.
- `on_error="raise"` atau `"skip"`.
- `evaluate` mengembalikan akurasi, presisi, recall, F1 macro, metrik per kelas,
  confusion matrix, dan waktu eksekusi.
- `compare_engines` membandingkan beberapa engine pada data yang sama.
- Laporan dapat disimpan sebagai JSON, CSV, atau Markdown.
- `save`/`load` menyimpan seluruh state termasuk vectorizer dan classifier.

### 5.5 Demo

`demo_absa.py` menyediakan tiga mode:

```powershell
# interaktif, pilih engine 1/2/3
.\.venv\Scripts\python.exe demo_absa.py

# demo bawaan empat kalimat (rule-based + SVM)
.\.venv\Scripts\python.exe demo_absa.py --demo

# analisis satu teks langsung
.\.venv\Scripts\python.exe demo_absa.py "kameranya bagus tapi baterainya cepat habis"
```

---

## 6. Verifikasi dan Kualitas

Perintah dan hasil pada 3 Desember 2026:

| Pemeriksaan | Perintah | Hasil |
|---|---|---|
| Unit test | `python -m pytest` | 294 lulus, 2 warning |
| Coverage | `python -m pytest --cov` | 97,22% (target PRD 80%) |
| Linting | `ruff check .` | Bersih |
| Build | `python -m build` | Wheel dan sdist terbentuk |
| Metadata paket | `twine check dist/*` | Lulus |
| Ukuran wheel | `dist/absa_library-0.1.0-py3-none-any.whl` | 2.087.855 byte (sekitar 1,99 MiB) |
| Instalasi bersih | venv terpisah, `pip install` wheel | `import absa_library` berhasil tanpa memuat `torch`/`transformers` |

Kebutuhan minimum: Python 3.9. Dependensi inti: `numpy`, `pandas`,
`scikit-learn`, `joblib`. `torch` dan `transformers` hanya untuk extra
`indobert`.

---

## 7. Metrik Model Pretrained

Model NB dan SVM dilatih pada 23.532 ulasan unik dataset AI Chatbots. Evaluasi
dilakukan pada 4.707 data uji (level kalimat, bukan level aspek).

| Engine | Akurasi | Macro-F1 |
|---|---|---|
| Naive Bayes (`ComplementNB`, alpha 0,3) | 64,41% | 53,57% |
| SVM (`LinearSVC` terkalibrasi) | 66,99% | 49,52% |

Catatan: macro-F1 lebih rendah dari akurasi karena kelas Netral minoritas dan
sulit dipisahkan. Metrik ini belum mewakili performa level aspek. Evaluasi level
aspek akan dilakukan pada M8 dengan gold set.

---

## 8. Data dan Aset Paket

Aset yang dibundel di `src/absa_library/data/`:

| Berkas | Isi | Jumlah |
|---|---|---|
| `lexicon_positive.txt` | Kata bermuatan positif | 156 |
| `lexicon_negative.txt` | Kata bermuatan negatif | 109 |
| `aspect_vocab.txt` | Kosakata aspek | 453 |
| `slang_dict.json` | Pasangan slang dan bentuk baku | 4.697 |
| `stopwords_id.txt` | Stop word Bahasa Indonesia | - |
| `vocab_id.txt` | Kosakata untuk koreksi ejaan | 4.951 |
| `negation.txt`, `intensifiers.json` | Penanda negasi dan penguat | - |
| `pretrained/naive_bayes.joblib` | Model NB terlatih | 849.712 byte |
| `pretrained/svm.joblib` | Model SVM terlatih | 1.144.390 byte |

Data mentah ada di `Data/raw/` dan tidak di-commit. Rincian lisensi ada pada
`NOTICE`: PRDECT-ID (CC BY 4.0), kamus alay dan Pujangga (MIT/Apache-2.0),
serta stop word dan leksikon internal (MIT).

---

## 9. Keterbatasan dan Bug Terbuka

### 9.1 Koreksi ejaan terlalu agresif

Kata valid berubah menjadi kata lain karena jarak edit diterima tanpa proteksi
yang cukup:

| Masukan | Berubah menjadi |
|---|---|
| `akting` | `paking` |
| `materi` | `baterai` |
| `dosen` | `pesen` |

Rencana: proteksi kata, pembatasan jarak, dan pemakaian kosakata umum, diuji
lewat ablasi tiga konfigurasi (Stage B).

### 9.2 Bias token pada Naive Bayes

Model dilatih pada level kalimat. Token yang menempel pada aspek, misalnya
`memorynya` dan `kamera-nya`, mendominasi prediksi sehingga sentimen aspek lain
ikut terbawa. Akhiran `-nya` juga belum dinormalisasi.

### 9.3 Kelas Netral lemah

Macro-F1 Netral masih rendah pada NB dan SVM. Perlu tuning (`TODO.md` T8),
penambahan data Netral, atau penyesuaian ambang.

### 9.4 Leksikon opini terbatas

Leksikon memuat 156 kata positif dan 109 kata negatif. Kata seperti `habis`,
`kaku`, dan `padat` belum tercakup. Ini penyebab sebagian kesalahan rule-based.

### 9.5 IndoBERT belum terlatih

Kerangka, `ModelManager`, dan alur simpan/muat sudah ada, tetapi checkpoint
belum di-fine-tune. Engine ini belum boleh diklaim berfungsi pada laporan.

### 9.6 Belum ada gold set

`Data/processed/` masih kosong. Semua metrik saat ini berasal dari data latih
AI Chatbots, bukan dari gold set open-domain, sehingga klaim generalitas belum
terbukti.

---

## 10. Rencana Lanjut

| Tahap | Isi | Keluaran |
|---|---|---|
| Stage A | Kontrak `AspectStrategy`, registry engine, `describe_engines()` | Ekstensi aspek dan engine tanpa mengubah `AspectAnalyzer` |
| Stage B | Proteksi koreksi ejaan, perluasan kosakata, ablasi A/B/C | Konfigurasi preprocessing yang lebih aman dan terukur |
| Stage C | Gold set 500 baris, split 80/20, evaluasi rule-based/NB/SVM | Tabel hasil Bab 4 |
| Stage D | `docs/`, notebook quickstart, demo chat dengan pilihan engine | Dokumentasi dan demo A |
| Demo B | LLM tool calling lewat `src/absa_library/tools.py` dan `demo/llm_tool.py` | Nilai tambah, opsional |
| Stage E | CI, build wheel bersih, tag `v0.2.0` | Rilis 0.2.0 |

Target 80%: pertengahan atau akhir Januari 2027, yaitu 80% ruang lingkup MVP
ditambah Bab 4 awal. Sisa 20% mencakup fine-tuning IndoBERT, perbandingan empat
engine penuh, rilis PyPI, dan penulisan bab.

Urutan prioritas: Stage A (kecil), Stage B (memperbaiki akurasi), Stage C
(penentu Bab 4). Stage C harus dimulai paling lambat awal Desember 2026 karena
anotasi 500 baris memakan waktu.

---

## 11. Struktur Repositori

```
TA/
├── AGENTS.md              aturan kerja agen
├── PRD.md                 dokumen kebutuhan produk
├── README.md              dokumentasi pengguna
├── CHANGELOG.md           riwayat versi
├── NOTICE                 atribusi dan lisensi data
├── TODO.md                daftar tugas
├── demo_absa.py           demo satu file
├── docs/
│   └── PROGRESS.md        dokumen ini
├── memory/
│   └── MEMORY.md          catatan sesi kerja
├── Data/                  data mentah (tidak di-commit)
│   ├── raw/
│   └── processed/         kosong, menunggu gold set
├── experiments/
│   ├── build_package_data.py
│   └── train_pretrained.py
├── src/absa_library/      kode library dan package data
├── tests/                 11 berkas, 294 test
└── dist/                  hasil build (tidak di-commit)
```

---

## 12. Referensi

- `README.md` — cara pakai, instalasi, contoh API.
- `PRD.md` — requirement, fase M0–M10, risiko, Open Questions.
- `CHANGELOG.md` — riwayat perubahan.
- `NOTICE` — atribusi data dan lisensi.
- `TODO.md` — status tugas harian.
- `memory/MEMORY.md` — catatan keputusan per sesi.
- Repositori: https://github.com/rmdhannni/Library-Aspect-Based-Sentimen-Analysis
