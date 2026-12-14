# Memory

## 2026-12-14 — Fase 1: API fungsi lepas (tahap pra-ABSA)

Tujuan: mengimplementasikan revisi dosen berupa API tahap yang dapat dipakai
terpisah, sehingga pengguna tidak wajib memakai seluruh pipeline atau memuat
model klasifikasi.

Keputusan:
- Fungsi level modul ditambahkan di `preprocessing.py`: `clean_text`,
  `tokenize`, `normalize_slang`, `correct_spelling`, `remove_stopwords`, dan
  `normalize_text`. Semua memakai satu instance `TextPreprocessor` default yang
  di-cache lewat `functools.cache` agar kamus tidak dimuat ulang tiap panggil.
- Modul baru `stages.py` berisi `preprocess(text, steps=None)`,
  `trace_preprocess(text)`, dan `preprocess_stats(text)`. Tahap yang dapat
  dipilih: `clean`, `reduce_repeated`, `slang`, `spell`, `stopwords`.
  `tokenize` dan `join` berjalan otomatis sebagai plumbing.
- `aspects.py` menambah `extract_aspects`, `segment_clause`, dan `split_clauses`
  sebagai fungsi lepas dengan extractor auto ter-cache.
- `__init__.py` mengekspor semua fungsi baru; API lama tidak diubah.
- README mendapat bagian "Tahap pra-ABSA (fungsi lepas)".

Hasil verifikasi:
- 323 tes lulus, coverage 97,08%, `ruff check` bersih.
- Ditemukan saat pengujian: kata "bagaimana" adalah stop word, sehingga
  `preprocess("gmn")` mengembalikan string kosong (slang mengubah "gmn" menjadi
  "bagaimana", lalu stop word dibuang). Ini perilaku benar pipeline penuh, tetapi
  perlu diingat saat menulis contoh dokumentasi.

File yang disentuh: `src/absa_library/preprocessing.py`,
`src/absa_library/stages.py` (baru), `src/absa_library/aspects.py`,
`src/absa_library/__init__.py`, `tests/test_stage_api.py` (baru), `README.md`.

Blocker: tidak ada.

Langkah lanjut: Fase 2 (proteksi koreksi ejaan), lalu push Fase 1 ke GitHub.

## 2026-12-14 — Perbaikan proposal PA di DOCX

Tujuan: memperbaiki proposal PA sesuai revisi dosen yang memindahkan titik berat
kontribusi ke lapisan pra-ABSA, sekaligus membereskan sisa template, typo, dan
bahasa yang bermakna luas.

Keputusan:
- Kontribusi utama = tahap pra-ABSA modular (API fungsi lepas + pipeline trace).
  Multi-engine tetap sebagai pendukung karena ada di judul.
- Dataset Bab 3.4 disesuaikan ke data repo: `ai_chatbots_reviews.csv` dan
  `prdect_id.csv`. Klaim scraping Tokopedia/Shopee dihapus.
- Arsitektur Bab 3 diubah dari "3 bagian" menjadi "5 lapisan".
- Evaluasi ditambah "Evaluasi Tahap Prapemrosesan" di Bab 2.2.7 dan Bab 3.3,
  plus baris baru di Tabel 3.1.

File yang disentuh:
- `docs/Panduan_Proposal_PA_SarjanaTerapan_A4.docx` (diubah).
- `docs/Panduan_Proposal_PA_SarjanaTerapan_A4.backup.docx` (baru, backup).
- `scripts/fix_proposal.py` (baru).

Hasil:
- Sisa template (Sistematika Penulisan dan intro Bab 3) diganti isi aktual.
- Typo diperbaiki: "Analisis Analisis", "pembelajaran.tersebut",
  "model pengembangan library", dan "polariasi".
- Tabel 2.1 Rule-Based: "Dependency Graph & POS Tags" menjadi "Jendela kata
  (token window) & kamus leksikon".
- Bab 2.2.2: tambah Reduksi Karakter Berulang dan Normalisasi Akhiran, urutan
  disamakan dengan kode (cleaning -> reduksi -> tokenisasi -> slang -> akhiran
  -> koreksi -> stopword).
- Bab 3.1: fitur "API Tahap yang Dapat Dipakai Terpisah (Modular Stage API)"
  menjadi fitur nomor satu.
- Gambar 3.1 diganti diagram 5 lapis (PNG dibuat dengan matplotlib, disisipkan
  menggantikan gambar 3-bagian lama).
- Tabel 3.1 ditambah baris "Tahap Prapemrosesan".
- "Roll Back" menjadi "Safe State" di seluruh dokumen.
- Bahasa absolut dilunakkan: mengeliminasi -> mengurangi, menjamin ->
  memastikan, mayoritas -> banyak, drastis -> signifikan, mumpuni -> siap pakai,
  dan sejenisnya.

Blocker: Gambar 3.2, 3.3, dan 3.4 belum dicek ulang relevansinya dengan teks
baru. Sitasi tetap tidak disentuh sesuai keputusan pengguna.

Langkah lanjut: bimbingan besok, lalu lanjut Fase 1 (API fungsi lepas) di kode.

## 2026-12-03 — Laporan progres PDF untuk logbook

Tujuan: membuat laporan progres proyek akhir dalam format DOCX dan PDF untuk
diunggah ke logbook bimbingan, dengan syarat PDF maksimal 1 MB.

Keputusan:
- Laporan dibuat ringkas 3 halaman tanpa halaman cover, memakai placeholder
  `[Nama Mahasiswa]`, `[NRP]`, `[Judul Proyek Akhir]`, dan `[Nama Pembimbing]`.
- Sumber isi diambil dari `docs/PROGRESS.md`, tetapi diringkas menjadi sembilan
  bagian: tujuan, capaian, status fase, verifikasi, metrik, kendala, rencana,
  permintaan arahan, dan penutup.
- Alat yang dipakai `python-docx` untuk menyusun DOCX dan Microsoft Word COM
  untuk ekspor PDF. Pandoc, LibreOffice, dan wkhtmltopdf tidak tersedia di
  mesin ini.
- Skrip pembuat laporan disimpan di `scripts/build_progress_report.py` agar
  laporan dapat dibuat ulang setelah data berubah.
- Format: A4, margin 4/3/3/3 cm, Times New Roman 12, spasi 1,15, tabel 10 pt,
  nomor halaman di footer, header tabel berulang saat tabel terpotong.

Hasil:
- `docs/laporan/laporan-progres-2026-12-03.docx` berukuran 39.206 byte.
- `docs/laporan/laporan-progres-2026-12-03.pdf` berukuran 140.493 byte,
  3 halaman, di bawah batas 1 MB.
- Tampilan sudah diperiksa secara visual per halaman: tabel tidak terpotong di
  tengah baris, header tabel berulang, dan tidak ada teks yang meluber.
- `pypdf`, `pypdfium2`, dan `pillow` hanya dipakai untuk verifikasi lalu
  di-uninstall dari venv. `python-docx` dan `pywin32` tetap terpasang karena
  dibutuhkan skrip.

File yang disentuh: `scripts/build_progress_report.py` (baru),
`docs/laporan/laporan-progres-2026-12-03.docx`, `docs/laporan/laporan-progres-2026-12-03.pdf`,
`README.md`, `TODO.md`, `memory/MEMORY.md`.

Blocker: tidak ada.

Langkah lanjut: isi identitas asli pada DOCX bila diperlukan, lalu lanjut
Stage A (`AspectStrategy` dan registry).

## 2026-12-03 — Dokumentasi progres `docs/PROGRESS.md`

Tujuan: menyediakan satu dokumen progres pengerjaan proyek akhir untuk lampiran
laporan dan bahan bimbingan, sekaligus menjawab pertanyaan pembimbing tentang
posisi model.

Keputusan:
- Bentuk dokumen: `docs/PROGRESS.md` di repo, bukan hanya PDF logbook.
- Dokumen memakai fase PRD `M0`–`M10` sebagai kerangka status, lalu memetakan
  label kerja internal `T1`–`T7` ke fase dan ID requirement. Alasan: `T1`–`T7`
  tidak ada di PRD, sehingga tidak bisa dipakai sebagai rujukan tunggal.
- Posisi penelitian dinyatakan eksplisit: model tidak dibangun dari nol,
  kontribusi ada pada lapisan library. Rujukan resmi: `OQ-6`, `FR-ML-06`, dan
  `FR-BERT-*` di PRD.
- Angka verifikasi dijalankan ulang, bukan disalin dari catatan lama.

Hasil verifikasi pada sesi ini:
- 294 test lulus, coverage 97,22%, `ruff check .` bersih.
- Wheel `absa_library-0.1.0-py3-none-any.whl` berukuran 2.087.855 byte
  (sekitar 1,99 MiB).
- Python venv lokal melaporkan versi 3.15.0; paket tetap mensyaratkan minimum
  Python 3.9.
- Jumlah aset: leksikon 156 positif dan 109 negatif, 453 kosakata aspek,
  4.697 entri slang, 4.951 kosakata koreksi ejaan.

File yang disentuh: `docs/PROGRESS.md` (baru), `README.md` (bagian
Dokumentasi), `TODO.md`, `memory/MEMORY.md`.

Status fase yang dicatat: M1, M3, M4, M6, M7 selesai; M2 sebagian (gold set
belum ada); M5 kerangka tanpa checkpoint; M8 belum; M9 build lulus tetapi belum
publish; M10 berjalan.

Blocker: gold set 500 baris belum dibuat dan keputusan pembimbing tentang jumlah
engine serta bentuk demo masih terbuka.

Langkah lanjut: Stage A (`AspectStrategy` dan registry), Stage B (proteksi
koreksi ejaan dan ablasi), lalu Stage C (gold set dan evaluasi tiga engine).

## 2026-11-25 — Push awal ke GitHub

Tujuan: menyimpan commit awal dan mengunggah seluruh kode library ke GitHub.

Hasil:
- Commit awal `0f23da9` dengan pesan
  `feat: add initial absa-library implementation (T1-T7)`.
- Branch lokal diubah dari `master` menjadi `main`.
- Remote `origin` dipasang ke
  https://github.com/rmdhannni/Library-Aspect-Based-Sentimen-Analysis.git
- Push branch `main` berhasil. Tag `v0.1.0` juga dibuat dan dipush.
- Total 56 file dan 18.295 baris masuk commit. `Data/`, `dist/`, dan `.venv/`
  tidak ikut karena di-ignore. Model pretrained NB dan SVM ikut.
- Working tree bersih dan branch `main` sudah tracking `origin/main`.
- Identitas git lokal diisi: `Yusuf Rahmadhani Asy'Ari` dan
  `ggdani137@gmail.com`.
- Muncul peringatan LF akan diganti CRLF di Windows. Ini normal dan tidak
  menggagalkan push.

Langkah lanjut: Stage A, yaitu kontrak `AspectStrategy`, registry, dan
`describe_engines()`.

## 2026-11-25 — Perencanaan 80% sidang progress, demo, dan push GitHub

Tujuan: menetapkan target 80% untuk sidang progress, memvalidasi cakupan MVP,
menguji demo satu file, dan menyiapkan repository GitHub.

Keputusan:
- Target 80% ditempatkan pada pertengahan atau akhir Januari 2027. Definisi 80%
  adalah 80% ruang lingkup MVP ditambah Bab 4 awal. Sisa 20% mencakup
  fine-tuning IndoBERT nyata, perbandingan empat engine penuh, rilis PyPI, dan
  penulisan bab.
- MVP wajib tetap berjalan dengan satu engine saja, yaitu `rule-based`, tanpa
  model pretrained dan tanpa internet. Engine NB, SVM, dan IndoBERT bersifat
  opsional serta harus gagal dengan pesan informatif, bukan crash.
- Evaluasi memakai dua lapis: gold set open-domain untuk membuktikan klaim
  general, dan subset aspek `Aplikasi/Layanan/Harga` untuk tabel perbandingan.
- Gold set dinaikkan menjadi 500 baris dengan komposisi usulan 250 ulasan AI
  Chatbots, 125 e-commerce, dan 125 edukasi atau film. Anotasi memakai
  pre-label otomatis, verifikasi penuh oleh penulis, dan 100 baris sampel oleh
  anotator kedua untuk Cohen's kappa.
- Engine untuk sidang progress: rule-based, Naive Bayes, dan SVM. IndoBERT
  tetap kerangka sampai setelah gate 80%.
- Koreksi ejaan akan memakai proteksi kata dan diputuskan lewat ablasi tiga
  konfigurasi: jarak 2 tanpa proteksi, jarak 1, serta jarak 2 dengan proteksi
  dan kosakata umum. Default boleh berubah menjadi nonaktif atau jarak 1 bila
  data mendukung, dan perubahan dari PRD dicatat sebagai deviasi.
- Demo A wajib: aplikasi chat sederhana dengan pilihan engine. Demo B menjadi
  nilai tambah: LLM memanggil library lewat tool calling. LLM hanya menjadi
  orkestrator, label tetap berasal dari library. Rencana teknis Demo B adalah
  `src/absa_library/tools.py`, `demo/llm_tool.py`, dan
  `docs/integrations/llm.md`.
- Dokumentasi dan notebook memakai Bahasa Indonesia. Docstring dan nama API
  tetap Bahasa Inggris.
- Nama paket `absa-library`, nama import `absa_library`, lisensi MIT.
- Repo GitHub yang dipakai:
  https://github.com/rmdhannni/Library-Aspect-Based-Sentimen-Analysis.git
  Repo masih kosong dan belum memiliki commit.
- Bimbingan 26 November 2026 akan memvalidasi empat hal: cukup tiga engine atau
  wajib empat, bolehkah window-based fallback menggantikan POS/dependency,
  bolehkah pre-label otomatis dengan verifikasi manusia, dan bentuk demo yang
  diterima.

Temuan penting:
- Ekstraksi aspek general secara desain, tetapi belum general secara kualitas.
  Contoh kegagalan: `akting` berubah menjadi `paking`, `materi` menjadi
  `baterai`, dan `dosen` menjadi `pesen` karena koreksi ejaan terlalu agresif.
- Leksikon opini hanya 156 kata positif dan 109 kata negatif. Kata `habis`,
  `kaku`, dan `padat` belum tersedia.
- Uji `kameranya bagus tapi memorynya cepat habis`: rule-based menghasilkan
  kamera Positif dan memory Positif (salah), Naive Bayes menghasilkan Netral
  dan Positif (salah), SVM menghasilkan Positif dan Negatif (benar tetapi
  confidence hanya sekitar 0,39). Penyebabnya model dilatih level kalimat,
  bias token `memorynya` dan `kamera-nya`, leksikon `habis` yang kosong, dan
  akhiran `-nya` yang belum dinormalisasi.
- Kondisi library saat ini: 294 test lulus, coverage 97,22%, ruff bersih,
  wheel 1,99 MB, build dan twine check lulus. Metrik pretrained level kalimat:
  Naive Bayes akurasi 64,41% dan macro-F1 53,57%; SVM akurasi 66,99% dan
  macro-F1 49,52% pada 4.707 data uji.
- Repo lokal belum memiliki commit, branch masih `master`, dan remote GitHub
  belum dipasang. `Data/`, `dist/`, dan `.venv/` sudah di-ignore. Model
  pretrained tetap ikut karena ada aturan unignore.
- `demo_absa.py` sudah dibuat pengguna dan berjalan. Mode interaktif memilih
  engine 1/2/3, sedangkan `--demo` menjalankan empat kalimat dengan rule-based
  dan SVM.

File yang disentuh: `demo_absa.py` dibuat oleh pengguna. Tidak ada perubahan
kode library pada sesi ini.

Blocker: keputusan pembimbing, kredensial GitHub, dan pelabelan gold set masih
menunggu.

Langkah lanjut: eksekusi Stage A (kontrak strategy aspek, registry,
`describe_engines()`, commit awal, push GitHub), lanjut Stage B (proteksi
koreksi ejaan dan ablasi), kemudian Stage C (gold set 500 baris dan evaluasi
tiga engine).

## 2026-11-21 — Implementasi library ABSA T1–T7

Tujuan: membangun paket Python `absa-library` sesuai `PRD.md` untuk milestone
T1 sampai T7 (library fungsional + test), setelah membersihkan folder `Data/`.

Keputusan:
- Aspek default bersifat open-domain (`aspects="auto"`). Mode kamus dan
  `aspects=None` tetap tersedia; `Aplikasi/Layanan/Harga` hanya contoh konfigurasi.
- Tiga kelas sentimen: `Positif`, `Negatif`, `Netral`. Rule-based memakai
  `neutral_margin=0.3` dan distribusi probabilitas berbasis sigmoid tergeser.
- NB memakai `ComplementNB(alpha=0.3)`; SVM memakai `LinearSVC` yang dibungkus
  `CalibratedClassifierCV(cv=3, method="sigmoid")`.
- Model pretrained NB dan SVM dilatih pada dataset AI Chatbots (23.532 ulasan
  unik) dan dibundel di `src/absa_library/data/pretrained/`.
- IndoBERT belum di-fine-tune nyata. Kerangka train/predict/save/load sudah ada
  dan diuji dengan backend palsu, sesuai kesepakatan.
- Kosakata koreksi ejaan diturunkan dari frekuensi token PRDECT-ID (CC BY 4.0).
  Leksikon sentimen, negasi, intensifier, dan kosakata aspek ditulis sendiri (MIT).
- Hasil build diverifikasi: wheel 1,99 MB, `twine check` lulus, instalasi di venv
  bersih berhasil, dan `import absa_library` tidak memuat `torch`/`transformers`.

File yang disentuh (utama): `pyproject.toml`, `README.md`, `CHANGELOG.md`,
`NOTICE`, `.gitignore`, `src/absa_library/*.py`,
`src/absa_library/engines/*.py`, `src/absa_library/data/*`,
`tests/*.py`, `experiments/build_package_data.py`,
`experiments/train_pretrained.py`.

Hasil verifikasi: 294 test lulus, coverage 97,22%, `ruff check` bersih,
`python -m build` menghasilkan `.whl` dan `.tar.gz`.

Blocker: belum ada. Catatan: akurasi pretrained NB 64,4% dan SVM 67,0% dengan
macro-F1 0,54 dan 0,50; kelas Netral masih lemah dan perlu dituning pada T8.

Langkah lanjut: putuskan commit awal, lalu masuk T8 (dataset berlabel, evaluasi
4 engine, tuning Netral, fine-tuning IndoBERT di Colab).

## 2026-11-21 — Setup caveman + memori

Tujuan: buat setiap prompt di `C:\laragon\www\TA` memakai skill caveman, dan simpan memori kerja.

Keputusan:
- Aktivasi caveman lewat `AGENTS.md` di root proyek (opsi A).
- Matikan sementara dengan "stop caveman" / "normal mode".
- Semua memori sesi dalam satu file `memory/MEMORY.md`, di-track git.
- Catatan memori ditulis prosa normal, bukan gaya caveman.

File disentuh: `AGENTS.md` (dibuat, lalu ditambah bagian `## Memory`), `TODO.md` (dibuat),
`memory/MEMORY.md` (dibuat).

Blocker: belum ada.

Langkah lanjut: putuskan commit awal, lalu mulai dokumentasi proyek TA.
