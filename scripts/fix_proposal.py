"""Perbaiki proposal PA di docs/Panduan_Proposal_PA_SarjanaTerapan_A4.docx.

Sekali jalan, idempoten-ish. Baca hasil verifikasi di stdout.
"""
from __future__ import annotations

import copy

import docx
from docx.text.paragraph import Paragraph

PATH = r"C:\laragon\www\TA\docs\Panduan_Proposal_PA_SarjanaTerapan_A4.docx"

doc = docx.Document(PATH)
ps = list(doc.paragraphs)

warnings: list[str] = []


def set_para_text(p: Paragraph, text: str) -> None:
    """Ganti seluruh isi paragraf, pertahankan format run pertama."""
    runs = p.runs
    if not runs:
        p.add_run(text)
        return
    first = runs[0]
    for r in runs[1:]:
        r._element.getparent().remove(r._element)
    first.text = text


def replace_in_para(idx: int, old: str, new: str) -> None:
    p = ps[idx]
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            return
    if old in p.text:
        # jatuh ke rewrite penuh (kehilangan italic, tapi akurat)
        set_para_text(p, p.text.replace(old, new))
        warnings.append(f"P{idx}: '{old}' lintas-run -> rewrite penuh")
        return
    warnings.append(f"P{idx}: '{old}' TIDAK DITEMUKAN")


def rewrite_para(idx: int, text: str) -> None:
    set_para_text(ps[idx], text)


def clone_insert_before(template_p: Paragraph, text: str, anchor_p: Paragraph) -> Paragraph:
    new_el = copy.deepcopy(template_p._p)
    anchor_p._p.addprevious(new_el)
    np = Paragraph(new_el, anchor_p._parent)
    set_para_text(np, text)
    return np


def clone_insert_after(template_p: Paragraph, text: str, anchor_p: Paragraph) -> Paragraph:
    new_el = copy.deepcopy(template_p._p)
    anchor_p._p.addnext(new_el)
    np = Paragraph(new_el, anchor_p._parent)
    set_para_text(np, text)
    return np


def move_before(p: Paragraph, anchor_p: Paragraph) -> None:
    anchor_p._p.addprevious(p._p)


# ---------------------------------------------------------------- bahasa (frasa)
PHRASES = [
    (27, "dalam jumlah yang sangat masif", "dalam jumlah yang besar"),
    (27, "sumber informasi utama bagi", "salah satu sumber informasi bagi"),
    (28, "tantangan teknis yang sangat besar", "tantangan teknis yang besar"),
    (28, "proses pembersihan teks (preprocessing) yang kompleks", "proses pembersihan teks (preprocessing)"),
    (29, "mayoritas riset dan eksperimen ABSA", "banyak riset dan eksperimen ABSA"),
    (30, "belum tersedia secara mumpuni", "belum tersedia dalam bentuk library yang siap pakai"),
    (31, "mengeliminasi hambatan teknis", "mengurangi hambatan teknis"),
    (31, "memusatkan fokusnya sepenuhnya", "memusatkan fokusnya"),
    (33, "karakteristik yang kompleks", "karakteristik yang beragam"),
    (36, "mengajukan suatu pendekatan baru", "mengajukan suatu pendekatan"),
    (36, "mengembangkan model pengembangan library", "mengembangkan library"),
    (37, "mengeliminasi hambatan teknis", "mengurangi hambatan teknis"),
    (39, "instrumen analisis sentimen yang efisien", "instrumen analisis sentimen yang dapat digunakan ulang"),
    (49, "tingkat informalitas yang sangat tinggi", "tingkat informalitas yang tinggi"),
    (49, "prapemrosesan yang canggih", "prapemrosesan yang memadai"),
    (49, "menurun drastis", "menurun signifikan"),
    (50, "Mayoritas riset dan pemodelan AI", "Banyak riset dan pemodelan AI"),
    (56, "secara cerdas memecah", "memecah"),
    (76, "cara yang jauh lebih kompleks", "cara yang lebih kompleks"),
    (82, "menjamin kualitas", "memastikan kualitas"),
    (86, "merangkum kompleksitas subsistem tersembunyi", "merangkum langkah-langkah internal subsistem"),
    (87, "secara instan dan lentur", "secara dinamis"),
    (95, "dibagi menjadi dua, yaitu", "dibagi menjadi tiga, yaitu"),
    (110, "Secara argumentatif, fitur-fitur", "Fitur-fitur"),
    (114, "menyembunyikan seluruh kerumitan subsistem backend", "merangkum langkah-langkah internal subsistem"),
    (118, "Menjamin stabilitas fungsional", "Meningkatkan keandalan fungsional"),
    (124, "Arsitektur Sistem 3 Bagian", "Arsitektur Library Berlapis"),
    (148, "dirancang agar sesederhana mungkin", "dirancang singkat dan jelas"),
    (151, "performa model yang baik", "performa model yang terukur"),
    (153, "menjamin keandalan kode", "memastikan keandalan kode"),
    (163, "Skenario evaluasi dilakukan untuk membandingkan keempat engine", "Sebagai pelengkap evaluasi tahap, skenario ini membandingkan keempat engine"),
    (171, "seberapa baik performa", "seberapa akurat performa"),
]

for idx, old, new in PHRASES:
    replace_in_para(idx, old, new)

# typo spesifik (lintas run)
# P55 "Analisis Analisis Sentimen" -> buang run pertama
if ps[55].runs and ps[55].runs[0].text.strip() == "Analisis":
    ps[55].runs[0].text = ""
else:
    warnings.append("P55: pola 'Analisis ' tidak persis")

# P46 "pembelajaran.tersebut" -> "pembelajaran tersebut"
fixed = False
for r in ps[46].runs:
    if r.text.endswith("pembelajaran."):
        r.text = r.text[: -len("pembelajaran.")] + "pembelajaran "
        fixed = True
        break
if not fixed:
    warnings.append("P46: 'pembelajaran.' tidak ditemukan")

# ---------------------------------------------------------------- template sisa
rewrite_para(41, "Sistematika penulisan buku proyek akhir ini terdiri atas lima bab yang "
                 "saling berurutan, sebagaimana dirangkum pada Tabel 1.1.")

rewrite_para(108, "Bab ini membahas desain sistem library yang dikembangkan, meliputi "
                  "deskripsi solusi, arsitektur sistem, perancangan komponen, skenario "
                  "pengujian dan evaluasi, serta sumber data penelitian. Pembahasan diawali "
                  "dengan penjelasan umum mengenai solusi yang ditawarkan untuk menjawab "
                  "permasalahan yang telah dirumuskan pada Bab 1.")

# ---------------------------------------------------------------- tabel sistematika
SISTEMATIKA = {
    "Bab 1": "Membahas latar belakang, permasalahan, tujuan, manfaat, dan sistematika penulisan.",
    "Bab 2": "Membahas deskripsi permasalahan, teori penunjang (ABSA, prapemrosesan teks, "
             "pendekatan multi-engine, dan rekayasa perangkat lunak), serta penelitian terkait.",
    "Bab 3": "Membahas deskripsi solusi, arsitektur sistem, perancangan komponen, skenario "
             "pengujian dan evaluasi, serta sumber data penelitian.",
    "Bab 4": "Membahas hasil pengujian unit, evaluasi tahap prapemrosesan, perbandingan "
             "performa mesin klasifikasi, dan demonstrasi integrasi library.",
    "Bab 5": "Membahas kesimpulan yang menjawab rumusan masalah dan saran untuk pengembangan selanjutnya.",
}
for row in doc.tables[0].rows[1:]:
    bab = row.cells[0].text.strip()
    if bab in SISTEMATIKA:
        cell = row.cells[1]
        for p in cell.paragraphs:
            if p.text.strip().startswith("Menjelaskan tentang apa saja"):
                set_para_text(p, SISTEMATIKA[bab])
                break
        else:
            warnings.append(f"Tabel sistematika {bab}: paragraf deskripsi tidak ditemukan")

# ---------------------------------------------------------------- tabel 2.1 (engine)
t = doc.tables[1]
for p in t.rows[1].cells[1].paragraphs:
    if "Dependency Graph" in p.text:
        set_para_text(p, "Jendela kata (token window) & kamus leksikon")
for p in t.rows[1].cells[2].paragraphs:
    if "lexicon" in p.text or "polariasi" in p.text:
        set_para_text(p, "Aturan kalkulasi skor leksikon dan polaritas")

# ---------------------------------------------------------------- bab 2.2.2 (tahap)
# tambah Reduksi Karakter setelah P68 (sebelum P69)
clone_insert_before(ps[69],
                    "Reduksi Karakter Berulang: Menyatukan perulangan karakter yang tidak "
                    'beraturan menjadi satu karakter, misalnya "bagussss" menjadi "bagus".',
                    ps[69])
# pindah slang (P71) ke sebelum koreksi ejaan (P70)
move_before(ps[71], ps[70])
# tambah Normalisasi Akhiran setelah slang (sebelum P70)
clone_insert_before(ps[70],
                    'Normalisasi Akhiran: Menghilangkan akhiran posesif "-nya" pada kata, '
                    'misalnya "kurirnya" menjadi "kurir", agar kata kembali ke bentuk dasar.',
                    ps[70])

# ---------------------------------------------------------------- bab 3.1 (fitur baru)
clone_insert_before(ps[111],
                    "API Tahap yang Dapat Dipakai Terpisah (Modular Stage API)",
                    ps[111])
clone_insert_before(ps[111],
                    "Menyediakan setiap tahap prapemrosesan dan ekstraksi aspek sebagai fungsi "
                    "yang dapat dipanggil secara mandiri tanpa harus menjalankan seluruh "
                    "pipeline. Pengguna yang hanya membutuhkan pembersihan teks cukup memanggil "
                    "fungsi pembersihan, tanpa memuat model klasifikasi.",
                    ps[111])

# ---------------------------------------------------------------- arsitektur berlapis
rewrite_para(125, "Berdasarkan Gambar 3.1, arsitektur library dirancang secara modular dan "
                  "terdiri atas lima lapisan yang saling berurutan. Setiap lapisan dapat "
                  "digunakan secara mandiri, sehingga pengguna tidak wajib menjalankan seluruh "
                  "pipeline. Penjelasan mengenai masukan (input), parameter, dan keluaran "
                  "(output) adalah sebagai berikut:")

rewrite_para(126, "Lapisan pertama adalah API Tahap Prapemrosesan. Lapisan ini menerima "
                  "masukan berupa teks berbahasa Indonesia informal, baik satu string (kalimat "
                  "tunggal) maupun list of strings (kumpulan kalimat). Pengguna dapat memanggil "
                  "setiap tahap secara terpisah, misalnya cleaning, normalisasi slang, koreksi "
                  "ejaan, dan penghapusan stop word, tanpa harus melalui tahap yang lain. "
                  "Lapisan kedua adalah Orkestrasi Pipeline. Lapisan ini menyusun tahap-tahap "
                  "prapemrosesan sesuai urutan yang dipilih pengguna dan menyediakan penelusuran "
                  "hasil (trace) pada setiap tahap, sehingga keluaran antara dapat diamati satu "
                  "per satu.")

rewrite_para(127, "Lapisan ketiga adalah Ekstraksi Aspek. Lapisan ini menerima teks yang telah "
                  "bersih dan mengidentifikasi aspek beserta klausa yang menyertainya melalui "
                  "segmentasi klausa dan pembobotan jarak. Lapisan keempat adalah Mesin "
                  "Klasifikasi Sentimen. Lapisan ini bersifat opsional dan menerapkan Strategy "
                  "Pattern melalui kelas abstrak BaseEngine. Berdasarkan parameter engine_type "
                  "yang dipilih pengguna, library mengarahkan teks ke salah satu Concrete "
                  "Strategy, yaitu RuleBasedEngine, NaiveBayesEngine, SVMEngine, atau "
                  "IndoBERTEngine. Khusus untuk mesin IndoBERT, diterapkan mekanisme Lazy "
                  "Loading yang memuat model hanya ketika dipanggil.")

rewrite_para(128, "Lapisan kelima adalah Output dan Evaluasi. Hasil prediksi dari mesin "
                  "klasifikasi diolah oleh kelas Evaluator untuk menghitung metrik performa, dan "
                  "dicatat oleh kelas Logger agar setiap proses terekam. Hasil akhir "
                  "dikembalikan dalam format yang terstruktur, seperti Dictionary atau DataFrame "
                  "pandas, yang berisi aspek, polaritas sentimen, dan confidence score.")

# ---------------------------------------------------------------- API dua lapis
rewrite_para(136, "Untuk memastikan library mudah digunakan, antarmuka API dirancang menyerupai "
                  "pengalaman pengguna (user experience) saat menggunakan library populer "
                  "seperti scikit-learn atau pandas. Library menyediakan dua lapis API. Lapis "
                  "pertama adalah API tahap, berupa fungsi-fungsi yang dapat dipanggil secara "
                  "terpisah, misalnya preprocess(text) untuk prapemrosesan, extract_aspects(text) "
                  "untuk ekstraksi aspek, dan segment_clause(text, aspect) untuk segmentasi "
                  "klausa. Lapis kedua adalah API lengkap, berupa kelas AspectAnalyzer dengan "
                  "metode analyze(texts) untuk prediksi sentimen dan evaluate(x_test, y_test) "
                  "untuk menghitung performa model. Dengan API tahap, pengguna yang hanya "
                  "membutuhkan pembersihan teks tidak perlu memuat mesin klasifikasi. Dengan API "
                  "lengkap, seluruh proses dijalankan sekaligus dan mengembalikan hasil dalam "
                  "format terstruktur. Contoh implementasi kode di Jupyter Notebook adalah "
                  "sebagai berikut:")

# ---------------------------------------------------------------- dataset (bab 3.4)
rewrite_para(180, "Menggunakan dataset ulasan aplikasi AI Chatbots berbahasa Indonesia yang "
                  "tersedia secara publik untuk melatih model klasifikasi dan menguji library. "
                  "Dataset ini memuat ulasan pengguna yang mengandung slang, singkatan, dan "
                  "kesalahan ketik, sehingga sesuai dengan karakteristik teks informal yang "
                  "menjadi fokus penelitian.")

set_para_text(ps[181], "Data Leksikal (PRDECT-ID)")

rewrite_para(182, "Menggunakan data token PRDECT-ID yang tersedia secara publik untuk membangun "
                  "kosakata koreksi ejaan. Data ini memuat daftar kata Bahasa Indonesia beserta "
                  "frekuensinya, yang digunakan sebagai acuan pada tahap koreksi ejaan dengan "
                  "jarak Damerau-Levenshtein.")

rewrite_para(184, "Setelah data terkumpul, data melewati proses penyaringan (filtering) dan "
                  "pelabelan (labeling). Setiap ulasan dilabeli polaritas sentimennya, yaitu "
                  "Positif, Negatif, atau Netral. Aspek diekstraksi secara otomatis "
                  "(open-domain) sehingga library tidak terikat pada satu skema kategori. "
                  "Pengguna yang membutuhkan skema kategori tetap dapat menyediakan kamus aspek "
                  "sendiri, misalnya kategori \"Aplikasi\", \"Layanan\", dan \"Harga\", sebagai "
                  "konfigurasi contoh.")

# ---------------------------------------------------------------- evaluasi tahap
# bab 2.2.7: tambah butir ketiga setelah P97
clone_insert_after(ps[97],
                   "Evaluasi Tahap Prapemrosesan: Mengukur kualitas setiap tahap pra-ABSA, "
                   "meliputi akurasi koreksi ejaan, cakupan normalisasi slang, dan pengaruh "
                   "setiap tahap terhadap hasil ekstraksi aspek melalui ablasi tahap.",
                   ps[97])

# bab 3.3: tambah subbab evaluasi tahap sebelum P162
clone_insert_before(ps[162], "Evaluasi Tahap Prapemrosesan", ps[162])
clone_insert_before(ps[162],
                    "Selain evaluasi model, library dievaluasi kualitas tahap pra-ABSAnya. "
                    "Pengujian dilakukan melalui ablasi, yaitu membandingkan keluaran setiap "
                    "tahap dan mengukur pengaruh masing-masing tahap terhadap token yang "
                    "dihasilkan serta terhadap kualitas ekstraksi aspek. Metrik yang diukur "
                    "meliputi akurasi koreksi ejaan, cakupan normalisasi slang, dan jumlah "
                    "token yang berubah pada setiap tahap.",
                    ps[162])

doc.save(PATH)

print("SELESAI")
if warnings:
    print("PERINGATAN:")
    for w in warnings:
        print(" -", w)
else:
    print("tanpa peringatan")
