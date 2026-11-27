"""stopword removal and contraction expansion."""
from pytextprep.steps.tokenize import word_tokenize
from importlib.resources import files
from pytextprep.validators import requires_str
from pytextprep.registry import register_step

import re
CONTRACTION_PATTERN = re.compile(r"\b\w+(?:['’]\w+)+\b")
NEGATIONS = frozenset({"not", "no", "nor"}) 
# A frozenset can't be changed by accident.

def _read_resource_lines(filename: str) -> list[str]:
    """Return non-empty, non-comment lines from a file in pytextprep/resources."""
    content = files("pytextprep.resources").joinpath(filename).read_text(encoding="utf-8")
    return [
        line.strip()
        for line in content.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def _load_contractions() -> dict[str, str]:
    """Load the contraction table as {contraction: expansion}."""
    table = {}
    for line in _read_resource_lines("contractions_en.tsv"):
        short, full = line.split("\t", 1)
        table[short] = full
    return table


STOPWORDS = frozenset(_read_resource_lines("stopwords_en.txt"))
CONTRACTIONS = _load_contractions()

@register_step("remove_stopwords")
@requires_str
def remove_stopwords(text: str, custom_words: list[str] | None = None, extra_only: bool = False) -> str:
    """Remove stopwords from the input text.

    Args:
        text (str): The input text from which to remove stopwords.
        custom_words (list[str] | None): A list of custom words to remove. Defaults to None.
        extra_only (bool, optional): If True, remove only custom_words and ignore the built-in list.

    Returns:
        str: The text with stopwords removed.

    Example:
        >>> remove_stopwords("This is not a good movie")
        'not good movie'
    """
    text = word_tokenize(text)
    result_text = []
    if custom_words is None:
        if extra_only:
            return " ".join(text).strip()
        else:
            for word in text :
                if word.lower() in NEGATIONS or word.lower() not in STOPWORDS:
                    result_text.append(word)
    else:
        custom_words = {word.lower() for word in custom_words}
        if extra_only:
            for word in text :
                if word.lower() in NEGATIONS or word.lower() not in custom_words:
                    result_text.append(word)
        else:
            for word in text :
                if word.lower() in NEGATIONS or (
                    (word.lower() not in STOPWORDS) and (word.lower() not in custom_words)
                ):
                    result_text.append(word)
    return " ".join(result_text)

def _expand_match(match: re.Match) -> str:
    """Return the expansion for one matched contraction, keeping its case."""
    word = match.group(0)
    expansion = CONTRACTIONS.get(word.replace("’", "'").casefold())

    if expansion is None:
        return word
    if word.isupper():
        return expansion.upper()
    if word[0].isupper():
        return expansion[0].upper() + expansion[1:]
    return expansion

@register_step("expand_contractions")
@requires_str
def expand_contractions(text:str)->str:
    """ Expand contractions in the input text.

    Args:
        text (str): The input text in which to expand contractions.

    Returns:
        str: The text with contractions expanded.

    Example:
        >>> expand_contractions("Don't worry, I'm here")
        'Do not worry, I am here'
    """
    return CONTRACTION_PATTERN.sub(_expand_match, text)



