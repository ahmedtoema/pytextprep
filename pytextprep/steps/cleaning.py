"""core text cleaning (case, whitespace, URLs, emails, punctuation, digits, mention)."""
import re 
import unicodedata
from pytextprep.validators import requires_str
from pytextprep.registry import register_step


WHITESPACE_PATTERN = re.compile(r'\s+')
URL_PATTERN = re.compile(r"(?:https?://|ftp://|www\.)[\w-]+(?:\.[\w-]+)+(?:/[\w.,@?^=%&:/~+#-]*[\w@?^=%&/~+#-])?",re.IGNORECASE)    
EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")    
REPEATING_CHAR_PATTERN = re.compile(r'(.)\1{2,}')

# additional 2 features 
MENTION_PATTERN = re.compile(r"(?<![\w.@])@\w+")
DIGIT_PATTERN = re.compile(r"\d+")

APOSTROPHES = {"'", "\u2019"}

def _collapse_whitespace(text: str) -> str:
    """Collapse whitespaces into a single space and strip both ends."""
    return WHITESPACE_PATTERN.sub(" ", text).strip()

@register_step("lowercase")
@requires_str
def lowercase(text:str)->str:
    """Lowercase the text.

    Args:
        text (str): The input text to be lowercased.

    Returns:
        str: The lowercased text.
        
    Example:
        >>> lowercase("NLP Rocks")
        'nlp rocks'
    """
    return text.casefold()

@register_step("normalize_whitespace")
@requires_str
def normalize_whitespace(text:str)->str:
    """Normalize whitespace in the text by replacing multiple spaces with a single space
    and stripping leading/trailing whitespace.

    Args:
        text (str): The input text to be normalized.

    Returns:
        str: The text with normalized whitespace.

    Example:
        >>> normalize_whitespace(" a b ")
        'a b'
    """
    return _collapse_whitespace(text)

@register_step("remove_urls")
@requires_str
def remove_urls(text:str, replace_with:str = "")->str:
    """Remove URLs from the text.

    Args:
        text (str): The input text from which URLs will be removed.
        replace_with (str, optional): The string to replace URLs with. Defaults to "".

    Returns:
        str: The text with URLs removed.

    Example:
        >>> remove_urls("go to https://a.io/x?y=1.")
        'go to .'
    """
    return _collapse_whitespace(URL_PATTERN.sub(f" {replace_with} ", text))

@register_step("remove_emails")
@requires_str
def remove_emails(text:str, replace_with: str = "")->str:
    """Remove emails from the text.

    Args:
        text (str): The input text from which emails will be removed.
        replace_with (str, optional): The string to replace emails with. Defaults to "".

    Returns:
        str: The text with emails removed.

    Example:
        >>> remove_emails("write to ali@iti.gov.eg today")
        'write to today'
    """
    return _collapse_whitespace(EMAIL_PATTERN.sub(f" {replace_with} ", text))

@register_step("remove_punctuation")
@requires_str
def remove_punctuation(text:str, keep_emojis:bool=True)->str:
    """Remove punctuation from the text.

    Args:
        text (str): The input text from which punctuation will be removed.
        keep_emojis (bool, optional): Whether to keep emojis in the text. Defaults to True.

    Returns:
        str: The text with punctuation removed.

    Example:
        >>> remove_punctuation("rock'n'roll!!")
        'rocknroll'
    """
    result = []

    for char in text:
        if char in APOSTROPHES:
            continue

        category = unicodedata.category(char)

        if category == "So" and keep_emojis: # Symbol,other : emoji 
            result.append(char)
        elif category.startswith(("P", "S")):
            result.append(" ")
        else:
            result.append(char)

    return _collapse_whitespace("".join(result))

@register_step("normalize_repeating_chars")
@requires_str
def normalize_repeating_chars(text:str, keep:int=1)->str:
    """ normalize repeating characters in the text by reducing 
    consecutive occurrences of the same character to a specified number.
    Args:
        text (str): The input text whose repeated characters will be reduced.
        keep (int, optional): The number of consecutive occurrences to keep. Defaults to 1.

    Returns:
        str: The text with repeating characters normalized.

    Example:
        >>> normalize_repeating_chars("sooo", keep=2)
        'soo'
    """
    if not isinstance(keep, int) or isinstance(keep, bool) or keep < 1:
        raise ValueError("keep must be a positive integer")
    return REPEATING_CHAR_PATTERN.sub(lambda match: match.group(1) * keep, text)


@register_step("remove_mentions")
@requires_str
def remove_mentions(text: str) -> str:
    """Remove @user mentions, leaving email addresses untouched.

    Args:
        text (str): The input text.

    Returns:
        str: The text without mentions.

    Example:
        >>> remove_mentions("thanks @iti_student!")
        'thanks !'
    """
    return _collapse_whitespace(MENTION_PATTERN.sub(" ", text))


@register_step("remove_digits")
@requires_str
def remove_digits(text: str) -> str:
    """Remove all digits.

    Args:
        text (str): The input text.

    Returns:
        str: The text without digits.

    Example:
        >>> remove_digits("Room 101B")
        'Room B'
    """
    return _collapse_whitespace(DIGIT_PATTERN.sub(" ", text))
