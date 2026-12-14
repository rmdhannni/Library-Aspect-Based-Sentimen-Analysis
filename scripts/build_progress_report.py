"""Bangun laporan progres proyek akhir dalam format DOCX lalu PDF.

Skrip ini menyusun dokumen ringkas 3-4 halaman dari isi ``docs/PROGRESS.md``
dan mengekspornya ke PDF memakai Microsoft Word (COM). Dipakai untuk lampiran
logbook bimbingan, sehingga ukuran PDF dijaga di bawah 1 MB.

Jalankan dari root repositori:

    .\\.venv\\Scripts\\python.exe scripts/build_progress_report.py

Prasyarat: ``python-docx`` dan ``pywin32`` terpasang, serta Microsoft Word
tersedia di mesin Windows.
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "laporan"
STEM = "laporan-progres-2026-12-03"

FONT = "Times New Roman"
FONT_SIZE = Pt(12)
MAX_PDF_BYTES = 1_000_000

IDENTITAS = [
    ("Nama", "[Nama Mahasiswa]"),
    ("NRP", "[NRP]"),
    ("Judul Proyek Akhir", "[Judul Proyek Akhir]"),
    ("Pembimbing", "[Nama Pembimbing]"),
    ("Bimbingan", "Ke-4, 3 Desember 2026, pukul 13.00 WIB"),
]

STATUS_FASE = [
    ("M1 - Setup dan desain", "Selesai", "Struktur paket, pyproject, skeleton, logger"),
    ("M2 - Data", "Sebagian", "Data mentah ada; gold set berlabel belum"),
    ("M3 - Preprocessing", "Selesai", "Seluruh FR-PRE-01 s.d. FR-PRE-14 teruji"),
    ("M4 - Engine klasik", "Selesai", "Rule-based, NB, SVM berfungsi"),
    ("M5 - IndoBERT", "Kerangka", "Tanpa checkpoint hasil fine-tuning"),
    ("M6 - Facade dan utility", "Selesai", "Analyzer, evaluator, validasi"),
    ("M7 - Testing", "Selesai", "294 test, coverage 97,22%"),
    ("M8 - Eksperimen", "Belum", "Menunggu gold set"),
    ("M9 - Packaging", "Sebagian", "Build lulus, belum rilis PyPI"),
    ("M10 - Penulisan", "Berjalan", "Bab 4 menunggu M8"),
]

VERIFIKASI = [
    ("Unit test", "294 lulus"),
    ("Coverage", "97,22% (target 80%)"),
    ("Ruff", "Bersih"),
    ("Build paket", "Wheel dan sdist terbentuk"),
    ("Twine check", "Lulus"),
    ("Ukuran wheel", "2.087.855 byte (sekitar 1,99 MiB)"),
]

METRIK = [
    ("Naive Bayes", "64,41%", "53,57%"),
    ("SVM", "66,99%", "49,52%"),
]


def _set_run(run, *, bold: bool = False, size=None, name: str = FONT) -> None:
    run.bold = bold
    run.font.name = name
    run.font.size = size or FONT_SIZE
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), name)


def _setup_document() -> Document:
    doc = Document()
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21.0)
    section.top_margin = Cm(3)
    section.bottom_margin = Cm(3)
    section.left_margin = Cm(4)
    section.right_margin = Cm(3)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = FONT_SIZE
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15

    for style_name in ("List Bullet", "List Number"):
        style = doc.styles[style_name]
        style.font.name = FONT
        style.font.size = FONT_SIZE

    _add_footer(section)
    return doc


def _add_footer(section) -> None:
    paragraph = section.footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _set_run(paragraph.add_run("Laporan Progres Proyek Akhir - halaman "), size=Pt(10))
    run = paragraph.add_run()
    _set_run(run, size=Pt(10))
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)


def _paragraph(doc: Document, text: str, *, align=None, space_after: int = 6):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(space_after)
    if align is not None:
        paragraph.alignment = align
    _set_run(paragraph.add_run(text))
    return paragraph


def _heading(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(12)
    paragraph.paragraph_format.space_after = Pt(6)
    paragraph.paragraph_format.keep_with_next = True
    _set_run(paragraph.add_run(text), bold=True, size=Pt(13))


def _bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.space_after = Pt(3)
        _set_run(paragraph.add_run(item))


def _table(
    doc: Document,
    headers: list[str],
    rows: list[tuple[str, ...]],
    *,
    widths: list[float],
    keep_together: bool = True,
) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    header_row = table.rows[0]
    table_header = OxmlElement("w:tblHeader")
    table_header.set(qn("w:val"), "true")
    header_row._tr.get_or_add_trPr().append(table_header)

    for index, header in enumerate(headers):
        cell = header_row.cells[index]
        cell.text = ""
        cell.width = Cm(widths[index])
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_after = Pt(2)
        _set_run(paragraph.add_run(header), bold=True, size=Pt(10))

    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cell = cells[index]
            cell.text = ""
            cell.width = Cm(widths[index])
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(2)
            _set_run(paragraph.add_run(value), size=Pt(10))

    for row in table.rows:
        cant_split = OxmlElement("w:cantSplit")
        row._tr.get_or_add_trPr().append(cant_split)

    if keep_together:
        for row in table.rows[:-1]:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    paragraph.paragraph_format.keep_with_next = True

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(0)


def build_document() -> Document:
    doc = _setup_document()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(2)
    _set_run(title.add_run("LAPORAN PROGRES PROYEK AKHIR"), bold=True, size=Pt(14))

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(12)
    _set_run(
        subtitle.add_run("Pengembangan Library Aspect-Based Sentiment Analysis"),
        size=Pt(12),
    )

    _table(doc, ["Keterangan", "Isi"], IDENTITAS, widths=[5.0, 9.0])

    _paragraph(
        doc,
        "Dokumen ini merangkum progres pengerjaan proyek akhir pada tahap "
        "library inti, hasil verifikasi terakhir, kendala yang masih terbuka, "
        "dan rencana tindak lanjut yang akan dilaporkan pada bimbingan ke-4.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )

    _heading(doc, "1. Tujuan Bimbingan")
    _paragraph(
        doc,
        "Bimbingan ini bertujuan melaporkan capaian implementasi library, "
        "meminta arahan atas keterbatasan yang masih terbuka, dan menyepakati "
        "prioritas pekerjaan sampai target 80% pada Januari 2027.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )

    _heading(doc, "2. Ringkasan Capaian")
    _bullets(
        doc,
        [
            "Library absa-library berjalan penuh untuk tiga engine: rule-based, "
            "Naive Bayes, dan SVM.",
            "Antarmuka tunggal AspectAnalyzer dengan engine yang dapat diganti "
            "saat runtime, ekstraksi aspek open-domain, evaluasi, dan persistensi.",
            "Preprocessing Bahasa Indonesia mencakup normalisasi slang, reduksi "
            "karakter, Damerau-Levenshtein, dan stop word yang aman negasi.",
            "Model Naive Bayes dan SVM dibundel sebagai model pretrained, "
            "sehingga library langsung dapat dipakai tanpa pelatihan ulang.",
            "Kode sudah diunggah ke GitHub dengan tag v0.1.0.",
        ],
    )

    _heading(doc, "3. Status terhadap Fase PRD")
    _paragraph(
        doc,
        "Status diukur memakai fase M0 sampai M10 pada PRD bagian 16.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    _table(
        doc,
        ["Fase", "Status", "Catatan"],
        STATUS_FASE,
        widths=[3.8, 2.3, 7.9],
        keep_together=False,
    )

    _heading(doc, "4. Hasil Verifikasi")
    _table(doc, ["Pemeriksaan", "Hasil"], VERIFIKASI, widths=[5.4, 8.6])

    _heading(doc, "5. Metrik Model Pretrained")
    _paragraph(
        doc,
        "Model dilatih pada 23.532 ulasan unik dataset AI Chatbots dan diuji "
        "pada 4.707 data uji level kalimat.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )
    _table(doc, ["Engine", "Akurasi", "Macro-F1"], METRIK, widths=[6.0, 4.0, 4.0])
    _paragraph(
        doc,
        "Macro-F1 lebih rendah daripada akurasi karena kelas Netral minoritas "
        "dan sulit dipisahkan. Metrik ini belum mewakili performa level aspek.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )

    _heading(doc, "6. Kendala yang Masih Terbuka")
    _bullets(
        doc,
        [
            "Koreksi ejaan terlalu agresif: akting menjadi paking, materi menjadi "
            "baterai, dan dosen menjadi pesen.",
            "Naive Bayes bias terhadap token yang menempel pada aspek, misalnya "
            "memorynya dan kamera-nya.",
            "Kelas Netral masih lemah pada Naive Bayes dan SVM.",
            "Leksikon opini terbatas: 156 kata positif dan 109 kata negatif.",
            "IndoBERT baru berupa kerangka tanpa checkpoint hasil fine-tuning.",
            "Gold set 500 baris belum dibuat sehingga klaim generalitas belum "
            "terbukti.",
        ],
    )

    _heading(doc, "7. Rencana Tindak Lanjut")
    _table(
        doc,
        ["Tahap", "Kegiatan", "Keluaran"],
        [
            ("Stage A", "AspectStrategy, registry engine, describe_engines()", "Ekstensi tanpa mengubah facade"),
            ("Stage B", "Proteksi koreksi ejaan dan ablasi A/B/C", "Preprocessing lebih aman"),
            ("Stage C", "Gold set 500 baris, split 80/20, evaluasi 3 engine", "Tabel hasil Bab 4"),
            ("Stage D", "Dokumentasi, notebook, demo chat", "Demo A"),
            ("Stage E", "CI, build bersih, tag v0.2.0", "Rilis 0.2.0"),
        ],
        widths=[2.4, 7.0, 4.6],
    )
    _paragraph(
        doc,
        "Prioritas: Stage A, lalu Stage B untuk memperbaiki akurasi, kemudian "
        "Stage C sebagai penentu Bab 4. Anotasi gold set harus dimulai paling "
        "lambat awal Desember 2026 karena memakan waktu.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )

    _heading(doc, "8. Hal yang Dimintakan Arahan")
    _bullets(
        doc,
        [
            "Jumlah engine yang diwajibkan: tiga engine atau empat engine dengan IndoBERT.",
            "Kebolehan pre-label otomatis dengan verifikasi manual untuk gold set.",
            "Bentuk demo yang diterima: demo chat atau LLM tool calling.",
            "Penerimaan kontribusi library sebagai novelty penelitian.",
        ],
    )

    _heading(doc, "9. Penutup")
    _paragraph(
        doc,
        "Library inti sudah selesai dan terverifikasi. Pekerjaan berikutnya "
        "berfokus pada perbaikan kualitas preprocessing dan pembuktian performa "
        "melalui gold set, bukan pada pembangunan model baru dari nol.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    )

    return doc


def convert_to_pdf(docx_path: Path, pdf_path: Path) -> int:
    """Ekspor DOCX ke PDF lewat Word COM. Kembalikan jumlah halaman."""
    import win32com.client  # noqa: PLC0415

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        document = word.Documents.Open(str(docx_path), ReadOnly=False)
        try:
            pages = int(document.ComputeStatistics(2))  # wdStatisticPages
            document.ExportAsFixedFormat(
                OutputFileName=str(pdf_path),
                ExportFormat=17,  # wdExportFormatPDF
                OpenAfterExport=False,
                OptimizeFor=0,
                CreateBookmarks=0,
            )
        finally:
            document.Close(False)
    finally:
        word.Quit()
    return pages


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    docx_path = OUT_DIR / f"{STEM}.docx"
    pdf_path = OUT_DIR / f"{STEM}.pdf"

    document = build_document()
    document.save(docx_path)
    print(f"DOCX: {docx_path} ({docx_path.stat().st_size} byte)")

    try:
        pages = convert_to_pdf(docx_path, pdf_path)
    except Exception as exc:  # noqa: BLE001
        print(f"Gagal ekspor PDF lewat Word: {exc}", file=sys.stderr)
        return 1

    size = pdf_path.stat().st_size
    print(f"PDF : {pdf_path} ({size} byte, {pages} halaman)")
    if size > MAX_PDF_BYTES:
        print("PDF melebihi 1 MB, perlu dikompres.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
