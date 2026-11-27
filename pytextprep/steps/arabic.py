"""Arabic text normalization."""
import re
from pytextprep.validators import requires_str
from pytextprep.registry import register_step

ARABIC_DIACRITICS_PATTERN = re.compile(r"[\u064B-\u0652\u0670]")  # tashkeel + dagger alef
ALEF_VARIANTS_PATTERN = re.compile(r"[\u0623\u0625\u0622]")       # أ إ آ
TATWEEL = "\u0640"        # ـ
BARE_ALEF = "\u0627"      # ا
ALEF_MAQSURA = "\u0649"   # ى
YAA = "\u064A"            # ي
TAA_MARBUTA = "\u0629"    # ة
HAA = "\u0647"            # ه

@register_step("normalize_arabic")
@requires_str
def normalize_arabic(text:str, taa_marbuta:bool=False)->str:
    """Normalize Arabic text.

    Args:
        text (str): The arabic input text to normalize.
        taa_marbuta (bool, optional): Whether to normalize taa marbuta. Defaults to False.

    Returns:
        str: The normalized Arabic text.

    Example:
        >>> normalize_arabic("أحمد")
        'احمد'
    """
    text = ARABIC_DIACRITICS_PATTERN.sub("", text)
    text = text.replace(TATWEEL, "")
    text = ALEF_VARIANTS_PATTERN.sub(BARE_ALEF, text)
    text = text.replace(ALEF_MAQSURA, YAA)
    if taa_marbuta :
        text = text.replace(TAA_MARBUTA, HAA)   
    return text