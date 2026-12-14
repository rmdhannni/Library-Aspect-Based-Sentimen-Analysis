# TODO

## Selesai
- [x] Fase 1 — API fungsi lepas: `clean_text`, `tokenize`, `normalize_slang`, `correct_spelling`, `remove_stopwords`, `normalize_text`, `preprocess`, `trace_preprocess`, `extract_aspects`, `segment_clause`, `split_clauses` + tes (323 lulus, coverage 97.08%)
- [x] Perbaiki proposal PA di `docs/Panduan_Proposal_PA_SarjanaTerapan_A4.docx` (fokus pra-ABSA, sisa template, typo, bahasa luas)
- [x] Aktifkan skill caveman otomatis di folder ini lewat `AGENTS.md`
- [x] Verifikasi `AGENTS.md` tidak di-ignore git
- [x] Tetapkan struktur memori: satu file `memory/MEMORY.md`
- [x] Tambah aturan baca/tulis memori ke `AGENTS.md`
- [x] Isi entri sesi pertama di `memory/MEMORY.md`
- [x] Bersihkan `Data/`: hapus Tokopedia, repo `.git` bersarang, Sastrawi root words, dan aset tak terpakai
- [x] Susun ulang `Data/raw/{ai_chatbots_reviews.csv, prdect_id.csv, lexicon/}` + `Data/processed/`
- [x] Inisialisasi git, `.gitignore`, `.venv`, dan instalasi editable
- [x] T1 — skeleton paket `src/absa_library`, `pyproject.toml`, exception, logger, resources, types
- [x] T2 — `preprocessing.py`: cleaning, case folding, reduksi karakter, slang, Damerau-Levenshtein, stop word aman negasi
- [x] T3 — `aspects.py`: ekstraksi otomatis, mode kamus, mode none, segmentasi klausa
- [x] T4 — `engines/rule_based.py`: leksikon, negasi, intensifier, jarak aspek
- [x] T5 — `engines/naive_bayes.py` + `engines/svm.py` + registry + model pretrained bawaan
- [x] T6 — `engines/indobert.py` + `model_manager.py` dengan lazy loading, fine-tuning, dan safe state
- [x] T7 — `analyzer.py`, `evaluator.py`, persistensi, `compare_engines`, validasi input
- [x] Data paket: kamus slang, stop word, kosakata, leksikon, negasi, intensifier, kosakata aspek
- [x] Unit test 294 kasus, coverage 97.22%
- [x] `ruff check` bersih
- [x] `python -m build` + `twine check` lulus
- [x] Instal wheel di venv bersih dan jalankan tiga engine non-BERT
- [x] README, CHANGELOG, dan NOTICE atribusi data
- [x] Susun rencana 80% sidang progress dan definisi MVP satu engine
- [x] Tetapkan evaluasi dua lapis dan gold set 500 baris
- [x] Buat `demo_absa.py` dan verifikasi rule-based, NB, dan SVM
- [x] Identifikasi bug generalitas koreksi ejaan dan bias token NB
- [x] Commit awal `0f23da9` dan push branch `main` + tag `v0.1.0` ke GitHub
- [x] `docs/PROGRESS.md` — progres, status fase M0–M10, pemetaan T1–T7, verifikasi, keterbatasan, rencana lanjut
- [x] `docs/laporan/laporan-progres-2026-12-03.pdf` — laporan ringkas 3 halaman untuk logbook (140.493 byte)

## Sedang dikerjakan
- [ ] Fase 2 — proteksi koreksi ejaan (`akting`/`materi`/`dosen`), default jarak edit, ablasi konfigurasi, tes regresi

## Berikutnya
- [ ] Fase 3 — `detect_negation`, `apply_intensifiers`, `split_clauses` sebagai fungsi lepas
- [ ] Fase 4 — README per tahap, `docs/stages.md`, demo dua mode (tahap + banding engine)
- [ ] Fase 5 — tes akhir, ablasi, metrik kegunaan, siap publish PyPI
- [ ] Gold set + evaluasi kualitas aspek (sampel 100–200 baris, kappa anotator kedua)
- [ ] Demo B — LLM tool calling lewat `src/absa_library/tools.py`
- [ ] T8 — tuning kelas Netral pada NB/SVM (macro-F1 masih lemah)
- [ ] Fine-tuning IndoBERT nyata di GPU/Colab
- [ ] CI + build wheel bersih + tag `v0.2.0`

## Ide / belum diputuskan
- [ ] Ganti ke plugin hook kalau model sering lupa load skill `caveman`
- [ ] Tambah aspek `Aplikasi/Layanan/Harga` sebagai konfigurasi contoh di dokumentasi
