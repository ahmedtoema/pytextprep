"""PyTextPrep: a lightweight, pure-Python text preprocessing library. © Ahmed Toema"""
from pytextprep.chaining import Text
from pytextprep.pipeline import Pipeline
from pytextprep.registry import register_step, get_step, available_steps
from pytextprep.exceptions import (
    PyTextPrepError,
    UnknownStepError,
    InvalidStepParamsError,
)
from pytextprep.steps.cleaning import (
    lowercase,
    normalize_whitespace,
    remove_urls,
    remove_emails,
    remove_punctuation,
    normalize_repeating_chars,
    remove_mentions,
    remove_digits
)
from pytextprep.steps.arabic import normalize_arabic
from pytextprep.steps.tokenize import word_tokenize, sent_tokenize
from pytextprep.steps.filtering import remove_stopwords, expand_contractions
from pytextprep.steps.morphology import stem
from pytextprep.trace import StepTrace, Trace

__version__ = "0.2.0"

__all__ = [
    "Pipeline",
    "register_step", "get_step", "available_steps",
    "PyTextPrepError", "UnknownStepError", "InvalidStepParamsError",
    "lowercase", "normalize_whitespace", "remove_urls", "remove_emails",
    "remove_punctuation", "normalize_repeating_chars", "normalize_arabic",
    "word_tokenize", "sent_tokenize",
    "remove_stopwords", "expand_contractions",
    "stem",
    "Text",
    "remove_mentions",
    "remove_digits",
    "Trace",
    "StepTrace",
    "__version__",
]