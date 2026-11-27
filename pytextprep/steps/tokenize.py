"""word and sentence tokenizers."""
import re
from pytextprep.validators import requires_str_list

SENTENCE_BOUNDARY_PATTERN = re.compile(r'(?<!\bDr\.)(?<!\bMr\.)(?<!\bMrs\.)(?<!\be\.g\.)(?<!\bi\.e\.)(?<!\betc\.)(?<=[.!?])\s+(?=[A-Z\d])')
WORD_PATTERN = re.compile(r"\w+(?:[-']\w+)*")

@requires_str_list
def word_tokenize(text:str)->list[str]:
    """ tokenize the input text into words.

    Args:
        text (str): The input text to tokenize.

    Returns:
        list: A list of tokens.

    Example:
        >>> word_tokenize("isn't it?")
        ["isn't", 'it']
    """

    return WORD_PATTERN.findall(text)


@requires_str_list
def sent_tokenize(text:str)->list[str]:
    """ tokenize the input text into sentences.

    Args:
        text (str): The input text to tokenize.

    Returns:
        list: A list of sentences.

    Example:
        >>> sent_tokenize("Pi is 3.14. Use e.g. this one!")
        ['Pi is 3.14.', 'Use e.g. this one!']
    """
    return SENTENCE_BOUNDARY_PATTERN.split(text)
