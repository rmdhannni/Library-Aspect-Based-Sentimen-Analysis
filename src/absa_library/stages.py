"""Modular preprocessing pipeline with step selection, tracing, and stats.

This module exposes the pre-ABSA stages as composable functions so users can
run the whole pipeline, a subset of stages, or inspect the intermediate result
of every stage without instantiating :class:`TextPreprocessor`.
"""

from __future__ import annotations

from collections.abc import Sequence

from .exceptions import InvalidInputError
from .preprocessing import (
    clean_text,
    correct_spelling,
    normalize_slang,
    reduce_repeated_chars,
    remove_stopwords,
    tokenize,
)

# Tahap "isi" yang dapat dipilih pengguna, dalam urutan kanonik pipeline.
CONTENT_STEPS = ("clean", "reduce_repeated", "slang", "spell", "stopwords")

__all__ = [
    "CONTENT_STEPS",
    "preprocess",
    "preprocess_stats",
    "trace_preprocess",
]


def _resolve_steps(steps: Sequence[str] | None) -> set[str]:
    """Validasi dan kembalikan himpunan tahap yang dipilih."""
    if steps is None:
        return set(CONTENT_STEPS)
    if isinstance(steps, str):
        raise InvalidInputError("Parameter steps harus berupa daftar nama tahap, bukan str.")
    unknown = [name for name in steps if name not in CONTENT_STEPS]
    if unknown:
        raise InvalidInputError(
            "Nama tahap tidak dikenal: "
            + ", ".join(sorted(set(unknown)))
            + ". Pilihan: "
            + ", ".join(CONTENT_STEPS)
        )
    return set(steps)


def _changed(before: Sequence[str], after: Sequence[str]) -> int:
    """Hitung token yang berubah antara dua daftar (pendekatan posisi)."""
    shared = min(len(before), len(after))
    changed = sum(1 for index in range(shared) if before[index] != after[index])
    return changed + abs(len(before) - len(after))


def _run(text: str, enabled: set[str]) -> tuple[str, list[dict], dict]:
    if not isinstance(text, str):
        raise InvalidInputError("Teks harus berupa str.")

    records: list[dict] = []
    value: str | list[str] = text

    def record(name: str, before: object, after: object) -> None:
        records.append({"name": name, "input": before, "output": after})

    if "clean" in enabled:
        out = clean_text(value)  # type: ignore[arg-type]
        record("clean", value, out)
        value = out

    if "reduce_repeated" in enabled:
        out = reduce_repeated_chars(value)  # type: ignore[arg-type]
        record("reduce_repeated", value, out)
        value = out

    tokens = tokenize(value)  # type: ignore[arg-type]
    record("tokenize", value, tokens)
    value = tokens
    token_count = len(tokens)

    if "slang" in enabled:
        before = list(value)
        out = normalize_slang(before)
        record("slang", before, out)
        value = out

    if "spell" in enabled:
        before = list(value)
        out = correct_spelling(before)
        record("spell", before, out)
        value = out

    if "stopwords" in enabled:
        before = list(value)
        out = remove_stopwords(before)
        record("stopwords", before, out)
        value = out

    joined = " ".join(value)
    record("join", value, joined)

    stats = {
        "tokens": token_count,
        "slang_replaced": 0,
        "corrected": 0,
        "stopwords_removed": 0,
    }
    for rec in records:
        name = rec["name"]
        if name == "slang":
            stats["slang_replaced"] = _changed(rec["input"], rec["output"])
        elif name == "spell":
            stats["corrected"] = _changed(rec["input"], rec["output"])
        elif name == "stopwords":
            stats["stopwords_removed"] = max(0, len(rec["input"]) - len(rec["output"]))

    return joined, records, stats


def _coerce(text: object) -> tuple[list[str], bool]:
    """Kembalikan (daftar teks, apakah input berupa str tunggal)."""
    if isinstance(text, str):
        return [text], True
    try:
        items = list(text)  # type: ignore[arg-type]
    except TypeError as err:
        raise InvalidInputError("Teks harus berupa str atau daftar str.") from err
    return items, False


def preprocess(text: str | Sequence[str], steps: Sequence[str] | None = None) -> str | list[str]:
    """Jalankan pipeline prapemrosesan dan kembalikan teks bersih.

    Parameters
    ----------
    text:
        Satu str atau daftar str.
    steps:
        Daftar tahap yang dijalankan, subset dari ``CONTENT_STEPS``. ``None``
        berarti seluruh tahap: clean, reduce_repeated, slang, spell, stopwords.
    """
    texts, single = _coerce(text)
    enabled = _resolve_steps(steps)
    results = [_run(item, enabled)[0] for item in texts]
    return results[0] if single else results


def trace_preprocess(text: str | Sequence[str], steps: Sequence[str] | None = None) -> dict | list[dict]:
    """Seperti :func:`preprocess`, tetapi mengembalikan hasil tiap tahap.

    Keluaran berisi ``final``, ``steps`` (daftar input/output tiap tahap), dan
    ``stats`` (jumlah token, slang diganti, ejaan dikoreksi, stop word dibuang).
    """
    texts, single = _coerce(text)
    enabled = _resolve_steps(steps)
    traces = []
    for item in texts:
        final, records, stats = _run(item, enabled)
        traces.append({"final": final, "steps": records, "stats": stats})
    return traces[0] if single else traces


def preprocess_stats(text: str | Sequence[str], steps: Sequence[str] | None = None) -> dict | list[dict]:
    """Kembalikan hanya ringkasan statistik prapemrosesan."""
    texts, single = _coerce(text)
    enabled = _resolve_steps(steps)
    stats = [_run(item, enabled)[2] for item in texts]
    return stats[0] if single else stats
