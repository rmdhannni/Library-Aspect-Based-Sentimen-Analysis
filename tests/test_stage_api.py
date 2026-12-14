"""Tests for the modular stage API (module-level functions and pipeline)."""

from __future__ import annotations

import pytest

from absa_library import (
    AspectMention,
    clean_text,
    correct_spelling,
    extract_aspects,
    normalize_slang,
    normalize_text,
    preprocess,
    preprocess_stats,
    reduce_repeated_chars,
    remove_stopwords,
    segment_clause,
    split_clauses,
    tokenize,
    trace_preprocess,
)
from absa_library.exceptions import InvalidInputError


class TestStageFunctions:
    def test_clean_text(self) -> None:
        assert clean_text("Barangnya Bagus Banget!!") == "barangnya bagus banget"

    def test_tokenize(self) -> None:
        assert tokenize("barang bagus") == ["barang", "bagus"]

    def test_normalize_slang_list(self) -> None:
        assert normalize_slang(["bgt", "gmn"]) == ["banget", "bagaimana"]

    def test_normalize_slang_str_autotokenize(self) -> None:
        assert normalize_slang("gmn") == ["bagaimana"]

    def test_correct_spelling_known_word_unchanged(self) -> None:
        assert correct_spelling(["bagus"]) == ["bagus"]

    def test_correct_spelling_accepts_str(self) -> None:
        assert correct_spelling("bagus") == ["bagus"]

    def test_remove_stopwords_list(self) -> None:
        assert remove_stopwords(["yang", "barang", "bagus"]) == ["barang", "bagus"]

    def test_remove_stopwords_str_autotokenize(self) -> None:
        assert remove_stopwords("yang barang bagus") == ["barang", "bagus"]

    def test_reduce_repeated_chars(self) -> None:
        assert reduce_repeated_chars("bagussss") == "bagus"

    def test_normalize_text(self) -> None:
        assert normalize_text("gmn") == "bagaimana"


class TestPreprocess:
    def test_full_pipeline_str(self) -> None:
        assert preprocess("Bagussss bgt!!") == "bagus banget"

    def test_full_pipeline_removes_stopword(self) -> None:
        assert preprocess("yang bagus") == "bagus"

    def test_batch_returns_list(self) -> None:
        assert preprocess(["bgt", "yang bagus"]) == ["banget", "bagus"]

    def test_steps_subset(self) -> None:
        # hanya clean + tokenisasi + join; slang TIDAK dijalankan
        assert preprocess("Gmn!!", steps=["clean"]) == "gmn"

    def test_steps_slang_only(self) -> None:
        assert preprocess("gmn kabar", steps=["slang"]) == "bagaimana kabar"

    def test_unknown_step_raises(self) -> None:
        with pytest.raises(InvalidInputError):
            preprocess("x", steps=["bogus"])

    def test_steps_as_str_raises(self) -> None:
        with pytest.raises(InvalidInputError):
            preprocess("x", steps="clean")

    def test_non_str_raises(self) -> None:
        with pytest.raises(InvalidInputError):
            preprocess(123)  # type: ignore[arg-type]


class TestTrace:
    def test_trace_structure(self) -> None:
        result = trace_preprocess("bgt banget")
        assert set(result) == {"final", "steps", "stats"}
        assert result["final"] == "banget banget"
        assert result["stats"]["slang_replaced"] == 1

    def test_trace_steps_have_io(self) -> None:
        result = trace_preprocess("gmn")
        names = [step["name"] for step in result["steps"]]
        assert "clean" in names
        assert "slang" in names
        assert "join" in names
        for step in result["steps"]:
            assert set(step) == {"name", "input", "output"}

    def test_trace_batch(self) -> None:
        result = trace_preprocess(["gmn", "yang bagus"])
        assert isinstance(result, list)
        assert len(result) == 2


class TestStats:
    def test_stats_tokens_and_stopwords(self) -> None:
        stats = preprocess_stats("yang bagus")
        assert stats["tokens"] == 2
        assert stats["stopwords_removed"] == 1

    def test_stats_slang(self) -> None:
        stats = preprocess_stats("bgt banget")
        assert stats["slang_replaced"] == 1

    def test_stats_batch(self) -> None:
        stats = preprocess_stats(["gmn", "yang bagus"])
        assert isinstance(stats, list)
        assert len(stats) == 2


class TestAspectStage:
    def test_extract_aspects(self) -> None:
        mentions = extract_aspects("barang bagus tapi kurir lama")
        assert isinstance(mentions, list)
        assert sorted(mention.aspect for mention in mentions) == ["barang", "kurir"]
        assert all(isinstance(mention, AspectMention) for mention in mentions)

    def test_extract_aspects_dictionary(self) -> None:
        mentions = extract_aspects(
            "barang bagus tapi harga mahal",
            aspects={"Produk": ["barang"], "Harga": ["harga"]},
        )
        labels = sorted({mention.aspect for mention in mentions})
        assert labels == ["Harga", "Produk"]

    def test_segment_clause(self) -> None:
        segment = segment_clause("barang bagus tapi kurir lama", "kurir")
        assert "kurir" in segment
        assert "barang" not in segment

    def test_split_clauses(self) -> None:
        assert split_clauses("barang bagus tapi kurir lama") == [
            "barang bagus",
            "tapi kurir lama",
        ]

    def test_split_clauses_single(self) -> None:
        assert split_clauses("barang bagus") == ["barang bagus"]
