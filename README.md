# pytextprep

**A lightweight, modular, pure-Python text preprocessing library.**

`pytextprep` provides reusable text preprocessing steps (cleaning, tokenization, filtering, stemming and Arabic normalization) and a `Pipeline` that chains them by name. It uses **only the Python standard library**: no NLTK, spaCy or other third-party packages, and no runtime downloads.

## Features

- **Cleaning:** lowercase (Unicode-aware `casefold`), whitespace normalization, URL and email removal, punctuation removal (emoji-aware), repeated-character normalization, @mention removal (emails are kept), digit removal.
- **Tokenization:** word tokenizer (keeps `isn't` and `state-of-the-art` together) and sentence tokenizer (knows `Dr.`, `e.g.`, `3.14`, …).
- **Filtering:** English stopword removal (negations are always kept) and contraction expansion.
- **Group 3:** Porter (1980) stemmer and Arabic normalization.
- **Pipeline:** steps are looked up in a registry by name, and names and parameters are validated when the pipeline is built.
- **Pipeline tracing:** `pipeline.explain(text)` shows what every step changed, word by word, which makes it easy to find the step responsible for an unexpected result.
- **Method chaining:** `Text("...").remove_urls().lowercase().value`, where every registered step is a method automatically.

## Project Structure

```text
pytextprep-project/
├── pytextprep/
│   ├── __init__.py          # public API, __all__, __version__
│   ├── registry.py          # register_step / get_step / available_steps
│   ├── pipeline.py          # Pipeline (lookup + calling only)
│   ├── exceptions.py        # PyTextPrepError and subclasses
│   ├── validators.py        # @requires_str / @requires_str_list
│   ├── trace.py             # Trace / StepTrace for Pipeline.explain
│   ├── chaining.py          # Text method chaining
│   ├── steps/
│   │   ├── __init__.py
│   │   ├── cleaning.py      # Group 1
│   │   ├── tokenize.py      # Group 2: tokenizers
│   │   ├── filtering.py     # Group 2: stopwords, contractions
│   │   ├── morphology.py    # Group 3: Porter stemmer
│   │   └── arabic.py        # Group 3: Arabic normalization
│   └── resources/
│       ├── __init__.py
│       ├── stopwords_en.txt
│       └── contractions_en.tsv
├── tests/
│   ├── test_cleaning.py
│   ├── test_tokenize.py
│   ├── test_filtering.py
│   ├── test_morphology.py
│   ├── test_arabic.py
│   ├── test_pipeline.py     # pipeline, registry, spec examples
│   ├── test_trace.py        # Pipeline.explain
│   └── test_chaining.py     # Text method chaining
├── README.md
├── LICENSE
└── pyproject.toml
```

## Installation

The library needs **Python 3.10+** and nothing else.

```bash
git clone https://github.com/Ahmedteima/pytextprep.git
cd pytextprep
```

You can use it straight from the cloned folder. To make it importable from anywhere, install it in editable mode:

```bash
pip install -e .
```

## Quick Start

### Example 1: individual functions

```python
from pytextprep import remove_urls, remove_punctuation, normalize_repeating_chars

raw_input = "   Check out https://example.com!! I looove NLP #2026 😊...   "
step1 = remove_urls(raw_input)            # 'Check out !! I looove NLP #2026 😊...'
step2 = remove_punctuation(step1)         # 'Check out I looove NLP 2026 😊'
step3 = normalize_repeating_chars(step2)
print(step3)
# Check out I love NLP 2026 😊
```

### Example 2: a pipeline

```python
from pytextprep import Pipeline

nlp_pipeline = Pipeline([
    ("remove_urls", {}),
    ("expand_contractions", {}),
    ("remove_punctuation", {"keep_emojis": False}),
    ("remove_stopwords", {"custom_words": ["check"]}),
    ("lowercase", {}),
])
raw_text = "I don't like spam emails! Visit https://test.com right NOW."
print("Raw:      ", raw_text)
print("Processed:", nlp_pipeline.transform(raw_text))
# Raw:       I don't like spam emails! Visit https://test.com right NOW.
# Processed: not like spam emails visit right
```

Step by step:

| After step | Text |
|---|---|
| `remove_urls` | `I don't like spam emails! Visit right NOW.` |
| `expand_contractions` | `I do not like spam emails! Visit right NOW.` |
| `remove_punctuation` | `I do not like spam emails Visit right NOW` |
| `remove_stopwords` | `not like spam emails Visit right` |
| `lowercase` | `not like spam emails visit right` |

### Example 3: Arabic

```python
from pytextprep import Pipeline

arabic = Pipeline([("normalize_arabic", {}), ("remove_punctuation", {})])
print(arabic.transform("أَهْلاً بِكُم في الـــمـعهد!!"))
# اهلا بكم في المعهد
```

## Usage

### Cleaning

```python
from pytextprep import (
    lowercase, normalize_whitespace, remove_urls, remove_emails,
    remove_punctuation, normalize_repeating_chars, remove_mentions, remove_digits,
)

print(lowercase("Straße"))
# strasse
print(normalize_whitespace("  a\t\tb\n c "))
# a b c
print(remove_urls("see https://a.io now", replace_with="<URL>"))
# see <URL> now
print(remove_emails("mail ali@iti.gov.eg now", replace_with="<EMAIL>"))
# mail <EMAIL> now
print(remove_punctuation("stop-words, don't!! 😊"))
# stop words dont 😊
print(remove_punctuation("stop-words, don't!! 😊", keep_emojis=False))
# stop words dont
print(normalize_repeating_chars("I looove it, sooo good"))
# I love it, so good
print(remove_mentions("thanks @iti_student!"))
# thanks !
print(remove_mentions("write to ali@iti.gov.eg"))
# write to ali@iti.gov.eg
print(remove_digits("Room 101B"))
# Room B
```

### Tokenization

```python
from pytextprep import word_tokenize, sent_tokenize

print(word_tokenize("State-of-the-art NLP, isn't it?"))
# ['State-of-the-art', 'NLP', "isn't", 'it']
print(sent_tokenize("Dr. Ali paid 3.5 EGP. It was cheap!"))
# ['Dr. Ali paid 3.5 EGP.', 'It was cheap!']
```

### Stopwords and contractions

```python
from pytextprep import remove_stopwords, expand_contractions

print(remove_stopwords("This is not a good movie"))
# not good movie
print(remove_stopwords("This is a good book", custom_words=["good"]))
# book
print(remove_stopwords("This is a good book", custom_words=["good"], extra_only=True))
# This is a book
print(expand_contractions("Don't worry, I'm here"))
# Do not worry, I am here
```

### Stemming and Arabic

```python
from pytextprep import stem, normalize_arabic

print(stem("The ponies are running"))
# the poni ar run
print(normalize_arabic("مُحَمَّدٌ"))
# محمد
print(normalize_arabic("مدرسة", taa_marbuta=True))
# مدرسه
```

### Pipeline options

```python
from pytextprep import Pipeline, available_steps

pipeline = Pipeline([
    ("lowercase", {}),
    ("remove_stopwords", {}),
    ("stem", {}),
])

print(pipeline.transform("THE QUICK BROWN FOXES ARE RUNNING"))
# quick brown fox run
print(pipeline.transform("THE QUICK BROWN FOXES ARE RUNNING", return_tokens=True))
# ['quick', 'brown', 'fox', 'run']
print(pipeline.transform_batch(["THE QUICK BROWN FOX", "PYTHON IS A GREAT LANGUAGE"]))
# ['quick brown fox', 'python great languag']
print(pipeline)
# Pipeline(steps=[('lowercase', {}), ('remove_stopwords', {}), ('stem', {})])
print(available_steps())
# ['lowercase', 'normalize_whitespace', 'remove_urls', 'remove_emails', 'remove_punctuation', 'normalize_repeating_chars', 'remove_mentions', 'remove_digits', 'normalize_arabic', 'remove_stopwords', 'expand_contractions', 'stem']
```

### Errors

Mistakes are caught when the pipeline is **built**, not when it runs:

```python
from pytextprep import Pipeline, PyTextPrepError, lowercase

try:
    Pipeline([("remove_url", {})])
except PyTextPrepError as error:
    print(type(error).__name__, error)
# UnknownStepError 'remove_url' is not a step. Did you mean 'remove_urls'?

try:
    Pipeline([("remove_punctuation", {"keep_emoji": False})])
except PyTextPrepError as error:
    print(type(error).__name__, error)
# InvalidStepParamsError remove_punctuation() got an unexpected parameter 'keep_emoji'

try:
    lowercase(42)
except TypeError as error:
    print(error)
# expected str, got int
```

### Adding your own step

```python
from pytextprep import Pipeline, register_step
from pytextprep.validators import requires_str

@register_step("reverse")
@requires_str
def reverse(text: str) -> str:
    return text[::-1]

print(Pipeline([("reverse", {})]).transform("abc"))
# cba
```

### Explaining a pipeline

When a pipeline's output looks wrong, `explain()` shows which step did what. It runs the same steps as `transform()` and records the text after each one, plus the words that step removed (`-`) and added (`+`):

```python
from pytextprep import Pipeline

pipeline = Pipeline([
    ("remove_urls", {}),
    ("expand_contractions", {}),
    ("remove_punctuation", {"keep_emojis": False}),
    ("remove_stopwords", {"custom_words": ["check"]}),
    ("lowercase", {}),
])
trace = pipeline.explain("I don't like spam emails! Visit https://test.com right NOW.")
print(trace)
# (input)              "I don't like spam emails! Visit https://test.com right NOW."
# remove_urls          "I don't like spam emails! Visit right NOW."
#                      -https://test.com
# expand_contractions  'I do not like spam emails! Visit right NOW.'
#                      -don't +do +not
# remove_punctuation   'I do not like spam emails Visit right NOW'
#                      -emails! -NOW. +emails +NOW
# remove_stopwords     'not like spam emails Visit right'
#                      -I -do -NOW
# lowercase            'not like spam emails visit right'
#                      -Visit +visit
```

The trace is also usable in code. `trace.output` is the same as `transform()`, and each entry in `trace.steps` is a read-only `StepTrace` with `step`, `params`, `before`, `after`, `removed`, `added`, `changed` and `summary`:

```python
print(trace.output)
# not like spam emails visit right
print([s.step for s in trace.steps if "NOW" in s.removed])
# ['remove_stopwords']
```

`transform()` is built on `explain()`, so both always run the steps in exactly the same way.

The word diff is **lazy**: `removed`, `added` and `summary` are computed the first time you read them, then cached. `transform()` never reads them, so it doesn't pay for diffs it would throw away. Measured on 10,000 sentences through the pipeline above, computing every diff up front made `transform()` about 3.5× slower than a plain loop over the steps; with the lazy diff the overhead is about 8%, the cost of keeping each step's text.

### Method chaining

Every registered step is also a method of `Text`. Each call returns a **new** `Text` (the original never changes), and `.value` gives the final string. The methods are looked up in the registry when you call them, so a new `@register_step` function is chainable automatically, with no changes to `Text`.

```python
from pytextprep import Text

result = (
    Text("I don't like spam!! Visit HTTPS://test.com NOW 😊")
    .remove_urls()
    .expand_contractions()
    .remove_punctuation(keep_emojis=False)
    .lowercase()
)
print(result.value)
# i do not like spam visit now
print(repr(Text("Hello").lowercase()))
# Text('hello')
print(Text("sooo good").normalize_repeating_chars(keep=2))
# soo good
```

An unknown method raises `AttributeError` with the same suggestion as `Pipeline`, for example `Text("x").remove_url()` gives `'remove_url' is not a step. Did you mean 'remove_urls'?`.

## API Reference

Every function takes a `str` and returns a `str` (the tokenizers return `list[str]`). Non-string input raises `TypeError: expected str, got <type>`, and an empty string returns `""` (or `[]` for tokenizers).

| Function | Parameters | Example | Test module |
|---|---|---|---|
| `lowercase` | `text` | `lowercase("Straße")` → `"strasse"` | `test_cleaning.py` |
| `normalize_whitespace` | `text` | `normalize_whitespace("  a\t\tb\n c ")` → `"a b c"` | `test_cleaning.py` |
| `remove_urls` | `text`, `replace_with=""` | `remove_urls("go to https://a.io/x?y=1.")` → `"go to ."` | `test_cleaning.py` |
| `remove_emails` | `text`, `replace_with=""` | `remove_emails("write to ali@iti.gov.eg today")` → `"write to today"` | `test_cleaning.py` |
| `remove_punctuation` | `text`, `keep_emojis=True` | `remove_punctuation("rock'n'roll!!")` → `"rocknroll"` | `test_cleaning.py` |
| `normalize_repeating_chars` | `text`, `keep=1` | `normalize_repeating_chars("sooo", keep=2)` → `"soo"` | `test_cleaning.py` |
| `remove_mentions` | `text` | `remove_mentions("thanks @iti_student!")` → `"thanks !"` | `test_cleaning.py` |
| `remove_digits` | `text` | `remove_digits("Room 101B")` → `"Room B"` | `test_cleaning.py` |
| `word_tokenize` | `text` | `word_tokenize("isn't it?")` → `["isn't", "it"]` | `test_tokenize.py` |
| `sent_tokenize` | `text` | `sent_tokenize("Pi is 3.14. Use e.g. this one!")` → `["Pi is 3.14.", "Use e.g. this one!"]` | `test_tokenize.py` |
| `remove_stopwords` | `text`, `custom_words=None`, `extra_only=False` | `remove_stopwords("THE end")` → `"end"` | `test_filtering.py` |
| `expand_contractions` | `text` | `expand_contractions("They’re here")` → `"They are here"` | `test_filtering.py` |
| `stem` | `text` | `stem("caresses ponies")` → `"caress poni"` | `test_morphology.py` |
| `normalize_arabic` | `text`, `taa_marbuta=False` | `normalize_arabic("أحمد")` → `"احمد"` | `test_arabic.py` |
| `Pipeline` | `steps`; `.transform(text, return_tokens=False)`; `.transform_batch(texts, return_tokens=False)`; `.explain(text)`; `.steps` | `Pipeline([]).transform("  Hi  ")` → `"  Hi  "` | `test_pipeline.py`, `test_trace.py` |
| `Trace` | returned by `Pipeline.explain`; `.text`, `.steps`, `.output`; `print()` shows the table | `Pipeline([("lowercase", {})]).explain("Hi").output` → `"hi"` | `test_trace.py` |
| `StepTrace` | one step of a `Trace`; `.step`, `.params`, `.before`, `.after`, `.removed`, `.added`, `.changed`, `.summary` | `trace.steps[0].removed` → `("don't",)` | `test_trace.py` |
| `register_step` | `name` | `@register_step("reverse")` | `test_pipeline.py` |
| `get_step` | `name` | `get_step("lowercase")` → the `lowercase` function | `test_pipeline.py` |
| `available_steps` | none | `available_steps()` → `["lowercase", ...]` | `test_pipeline.py` |
| `Text` | `value`; every registered step as a method (same parameters, minus `text`); `.value` | `Text("A B").lowercase().value` → `"a b"` | `test_chaining.py` |

**Exceptions** (all in `test_pipeline.py`): `PyTextPrepError` is the base class; `UnknownStepError` (unknown step name, with a "did you mean" suggestion) and `InvalidStepParamsError` (parameter not in the step's signature) are raised when a `Pipeline` is built.

## Group 3 Features: What and Why

- **Porter stemmer (`stem`, `steps/morphology.py`):** implements Martin Porter's original 1980 algorithm, steps 1a–5b. I chose it because I wanted to see how libraries like NLTK deal with stemming algorithms internally. Calling `PorterStemmer().stem()` from NLTK hides all the work, so I wrote the algorithm myself from the original paper, without copying any library code. That meant implementing the ideas a stemming library is built on: deciding whether a letter is a consonant (`y` depends on the letter before it), computing the measure *m* of a stem, and applying suffix rules in order, each guarded by a condition. It also showed me why NLTK offers more than one mode: the original algorithm has known quirks (`are` → `ar`), and libraries add their own extensions on top of it. Porter is a good algorithm to study this way because it is purely rule-based, so it needs no word lists or training data, and every rule can be checked against the paper. Stemming also shrinks the vocabulary for search and classification (`connected`, `connecting`, `connection` → `connect`).
- **Arabic normalization (`normalize_arabic`, `steps/arabic.py`):** removes diacritics (tashkeel, including the dagger alef) and tatweel, unifies `أ إ آ` to `ا` and `ى` to `ي`, and optionally maps `ة` to `ه`. I chose it because Arabic text on the web writes the same word in many forms (`أحمد` / `احمد` / `أَحْمَد`), and without normalization these count as different words.

## Running Tests

The tests use only Python's built-in `unittest`:

```bash
python -m unittest discover -s tests -v
```

Run one module:

```bash
python -m unittest discover -s tests -p "test_cleaning.py" -v
```

The `Example:` sections in the docstrings are runnable too:

```bash
python -m doctest -v pytextprep/steps/cleaning.py
```

## Architecture

- **Steps** (`steps/`): each preprocessing function exists in exactly one place and is registered once with `@register_step("name")`.
- **Registry** (`registry.py`): maps step names to functions; unknown names get a `difflib` suggestion.
- **Pipeline** (`pipeline.py`): contains no cleaning logic. It validates step names and parameters with `inspect.signature` at build time, then calls the steps in order. Steps run in one place only, `explain()`; `transform()` returns the trace's output.
- **Tracing** (`trace.py`): read-only `Trace` and `StepTrace` records, plus a word-level diff built on `difflib.SequenceMatcher`. The diff is computed lazily and cached per step, so `transform()` stays almost as fast as a plain loop.
- **Validators** (`validators.py`): the `@requires_str` / `@requires_str_list` decorators enforce the str-input rule in one place. They use `functools.wraps`, so `help()` and `inspect.signature` still show the real parameters.
- **Resources** (`resources/`): word lists are loaded once with `importlib.resources`.
- **Chaining** (`chaining.py`): `Text.__getattr__` turns any registered step name into a method that returns a new `Text`, so there is no per-step code to keep in sync.
- All regular expressions are compiled once at module level.

**Adding a step:** writing one decorated function in an existing `steps/` module is enough; `Pipeline` and the registry need no changes. A **new** module must also be imported in `pytextprep/__init__.py` so its decorators run (and listed in `__all__` to be exported).

## Known Limitations

- `remove_urls` only detects URLs starting with `http://`, `https://`, `ftp://` or `www.` (in any letter case); a bare domain like `example.com` is kept.
- `remove_emails` matches ASCII addresses only.
- `remove_mentions` treats a handle as letters, digits and `_` only, so `@ali.b` loses `@ali` but keeps `.b`.
- `remove_digits` replaces digits with a space, so they split words: `mp3` → `mp`, and `abc123def` → `abc def`.
- `remove_punctuation(keep_emojis=True)` keeps every Unicode "Symbol, other" character, so `©` and `°` are kept along with emojis (there is no dedicated `is_emoji` check).
- `sent_tokenize` knows a fixed list of abbreviations (`Dr.`, `Mr.`, `Mrs.`, `e.g.`, `i.e.`, `etc.`) and splits only before a capital letter or digit, so a sentence starting in lowercase, or one after a closing quote (`"Stop." Then`), is not split.
- `word_tokenize` splits decimals (`3.14` → `3`, `14`) and treats `_` as a letter.
- Token-based steps (`remove_stopwords`, `stem`) drop punctuation and rejoin words with single spaces.
- `expand_contractions` has one expansion per contraction: `he's` always becomes `he is` (never `he has`), and `I'd` always becomes `I would`.
- `stem` is English-only and always returns lowercase.
- `normalize_arabic` does not change hamza on waw/yaa (`ؤ`, `ئ`); there is no Arabic stopword list.
- `explain()` compares whitespace-separated words, so a word with attached punctuation counts as replaced (`emails!` → `emails` shows as `-emails! +emails`), and a change inside a word is shown as a whole-word replacement.
- `Text` only chains registered steps; the tokenizers return lists, so they are not methods of `Text`. A wrong parameter is reported when the method is called (Python's own `TypeError`), not earlier as in `Pipeline`.
- The decorators `register_step`, `requires_str` and `requires_str_list` have no `Callable` type hints.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

---

**Author:** Ahmed Toema
