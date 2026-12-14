"""Aspect-Based Sentiment Analysis for informal Indonesian text.

Quick start
-----------
>>> from absa_library import AspectAnalyzer
>>> analyzer = AspectAnalyzer()
>>> analyzer.analyze("barang bagus tapi kurir lama")
[{'text': 'barang bagus tapi kurir lama', 'aspect': 'barang', 'sentiment': 'Positif', ...},
 {'text': 'barang bagus tapi kurir lama', 'aspect': 'kurir', 'sentiment': 'Negatif', ...}]
"""

from __future__ import annotations

import logging

from .analyzer import AspectAnalyzer, available_engines
from .aspects import (
    AspectExtractor,
    AspectMention,
    extract_aspects,
    segment_clause,
    split_clauses,
)
from .engines import (
    BaseEngine,
    IndoBERTEngine,
    NaiveBayesEngine,
    RuleBasedEngine,
    SVMEngine,
    create_engine,
    register_engine,
)
from .evaluator import Evaluator
from .exceptions import (
    AbsaError,
    EngineNotFittedError,
    InvalidInputError,
    ModelLoadError,
    ResourceError,
    UnsupportedEngineError,
)
from .lexicon import SentimentLexicon, load_lexicon
from .logger import Logger, configure_logging, get_logger
from .model_manager import ModelManager
from .preprocessing import (
    PreprocessConfig,
    TextPreprocessor,
    clean_text,
    correct_spelling,
    damerau_levenshtein,
    normalize_slang,
    normalize_text,
    reduce_repeated_chars,
    remove_stopwords,
    tokenize,
)
from .stages import preprocess, preprocess_stats, trace_preprocess
from .version import __version__

logging.getLogger(__name__).addHandler(logging.NullHandler())

__all__ = [
    "AbsaError",
    "AspectAnalyzer",
    "AspectExtractor",
    "AspectMention",
    "BaseEngine",
    "EngineNotFittedError",
    "Evaluator",
    "IndoBERTEngine",
    "InvalidInputError",
    "Logger",
    "ModelLoadError",
    "ModelManager",
    "NaiveBayesEngine",
    "PreprocessConfig",
    "ResourceError",
    "RuleBasedEngine",
    "SVMEngine",
    "SentimentLexicon",
    "TextPreprocessor",
    "UnsupportedEngineError",
    "__version__",
    "available_engines",
    "clean_text",
    "configure_logging",
    "correct_spelling",
    "create_engine",
    "damerau_levenshtein",
    "extract_aspects",
    "get_logger",
    "load_lexicon",
    "normalize_slang",
    "normalize_text",
    "preprocess",
    "preprocess_stats",
    "reduce_repeated_chars",
    "register_engine",
    "remove_stopwords",
    "segment_clause",
    "split_clauses",
    "tokenize",
    "trace_preprocess",
]
