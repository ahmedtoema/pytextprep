"""Porter (1980) stemmer."""
from pytextprep.validators import requires_str
from pytextprep.registry import register_step
from pytextprep.steps.tokenize import word_tokenize


class PorterStemmer:
    """ Implementation of the Porter Stemming Algorithm.
    steps 1-5 are implemented as described in the original paper by Martin Porter (1980).
    - Step 1a: SSES -> SS, IES -> I, SS -> SS, S -> (delete)
    - Step 1b: (m>0) EED -> EE, (*v*) ED -> (delete), (*v*) ING -> (delete)
    - Step 1c: (*v*) Y -> I
    - Step 2: (m>0) ATIONAL -> ATE, (m>0) TIONAL -> TION, (m>0) ENCI -> ENCE, (m>0) ANCI -> ANCE,
              (m>0) IZER -> IZE, (m>0) ABLI -> ABLE, (m>0) ALLI -> AL, (m>0) ENTLI -> ENT,
              (m>0) ELI -> E, (m>0) OUSLI -> OUS, (m>0) IZATION -> IZE, (m>0) ATION -> ATE,
              (m>0) ATOR -> ATE, (m>0) ALISM -> AL, (m>0) IVENESS -> IVE, (m>0) FULNESS -> FUL,
              (m>0) OUSNESS -> OUS, (m>0) ALITI -> AL, (m>0) IVITI -> IVE, (m>0) BILITI -> BLE
    - Step 3: (m>0) ICATE -> IC, (m>0) ATIVE -> (delete), (m>0) ALIZE -> AL, (m>0) ICITI -> IC,
              (m>0) ICAL -> IC, (m>0) FUL -> (delete), (m>0) NESS -> (delete)
    - Step 4: (m>1) AL -> (delete), (m>1) ANCE -> (delete), (m>1) ENCE -> (delete), (m>1) ER -> (delete),
              (m>1) IC -> (delete), (m>1) ABLE -> (delete), (m>1) IBLE -> (delete), (m>1) ANT -> (delete),
              (m>1) EMENT -> (delete), (m>1) MENT -> (delete), (m>1) ENT -> (delete), (m>1) ION -> (delete),
              (m>1) OU -> (delete), (m>1) ISM -> (delete), (m>1) ATE -> (delete), (m>1) ITI -> (delete),
              (m>1) OUS -> (delete), (m>1) IVE -> (delete), (m>1) IZE -> (delete)
    - Step 5a: (m>1) E -> (delete), (m=1 and not *o) E -> (delete)
    - Step 5b: (m>1 and *d and *L) -> (delete)

    Example:
        >>> PorterStemmer().stem("relational")
        'relat'
    """
    VOWELS = 'aeiou'

    def stem(self,word:str) -> str:
        """ returns the stem of the input word using the Porter Stemming Algorithm.
        """
        w = word.lower()

        if len(w) <= 2:
            return w

        # Step 1

        w = self.step_1a(w)
        w = self.step_1b(w)
        w = self.step_1c(w)  

        # Step 2 , 3 , 4

        w = self.step_2(w)
        w = self.step_3(w)
        w = self.step_4(w)

        # Step 5

        w = self.step_5a(w)
        w = self.step_5b(w)

        return w

    def is_consonant(self,word: str, i :int) -> bool:
        """ returns True if the character at index i in the word is a consonant.
        treats 'y' as a consonant if it is preceded by a vowel, and as a vowel 
        if it is preceded by a consonant.
        """
        ch = word[i]

        if ch in self.VOWELS:
            return False
        if ch == 'y':
            return i == 0 or not self.is_consonant(word,i-1)
        return True

    def measure(self,stem: str) -> int:
        """Compute Porter's measure (m) for the given stem.
        ''m'' is the count of VC sequences in the stem, where V is a vowel and C is a consonant.
        and used in many suffix removal rules to determine whether a suffix should be removed or not.
        """
        m = 0
        is_prev_vowel = False
        for i in range(len(stem)):
            is_cons = self.is_consonant(stem,i)
            if not is_cons:
                is_prev_vowel = True
            elif is_prev_vowel:
                m += 1
                is_prev_vowel = False
        return m

    def contains_vowel(self,stem: str) -> bool:
        """ returns True if the stem contains at least one vowel.
        """
        for i in range(len(stem)):
            if not self.is_consonant(stem,i):
                return True
        return False

    def ends_with_double_consonant(self,stem: str) -> bool:
        """ returns True if the stem ends with a double consonant.
        """
        if len(stem) < 2:
            return False
        return stem[-1] == stem[-2] and self.is_consonant(stem,len(stem)-1)

    def ends_with_cvc(self,stem: str) -> bool:
        """ returns True if the stem ends with a CVC sequence,
        where the final consonant is not 'w', 'x', or 'y'.
        """
        if len(stem) < 3:
            return False
        return (self.is_consonant(stem,len(stem)-1) and
                not self.is_consonant(stem,len(stem)-2) and
                self.is_consonant(stem,len(stem)-3) and
                stem[-1] not in 'wxy')

    def replace_suffix_if_measure(
        self,word: str,suffix: str,replacement: str,measure_threshold: int) -> str:
        """ replaces the suffix of the word with the replacement
        if the measure of the stem is greater than the threshold.
        """
        if word.endswith(suffix):
            stem = word[:-len(suffix)]
            if self.measure(stem) > measure_threshold:
                return stem + replacement
        return word

    def step_1a(self,word: str) -> str:
        """ Step 1a of the Porter Stemming Algorithm.
        SSES -> SS, IES -> I, SS -> SS, S -> (delete)
        """
        if word.endswith('sses'):
            return word[:-2]
        elif word.endswith('ies'):
            return word[:-2]
        elif word.endswith('ss'):
            return word
        elif word.endswith('s'):
            return word[:-1]
        else:
            return word

    def step_1b(self, word: str) -> str:
        """Apply Step 1b of the Porter Stemming Algorithm. for the suffixes EED, ED, and ING.
        (m>0) EED -> EE, (*v*) ED -> (delete), (*v*) ING -> (delete)
        """
        stem = word
        suffix_removed = False

        if word.endswith('eed'):
            candidate = word[:-3]
            if self.measure(candidate) > 0:
                return candidate + 'ee'
            return word

        elif word.endswith('ed'):
            candidate = word[:-2]
            if self.contains_vowel(candidate):
                stem = candidate
                suffix_removed = True

        elif word.endswith('ing'):
            candidate = word[:-3]
            if self.contains_vowel(candidate):
                stem = candidate
                suffix_removed = True

        if not suffix_removed:
            return word

        if stem.endswith(('at', 'bl', 'iz')):
            return stem + 'e'

        elif self.ends_with_double_consonant(stem) and stem[-1] not in 'lsz':
            return stem[:-1]

        elif self.measure(stem) == 1 and self.ends_with_cvc(stem):
            return stem + 'e'

        return stem

    def step_1c(self,word: str) -> str:
        """ Step 1c of the Porter Stemming Algorithm.
        (*v*) Y -> I
        """
        if word.endswith('y'):
            stem = word[:-1]
            if self.contains_vowel(stem):
                return stem + 'i'
        return word
    
    def step_2(self,word: str) -> str:
        """ Step 2 of the Porter Stemming Algorithm.
        (m>0) ATIONAL -> ATE, (m>0) TIONAL -> TION, (m>0) ENCI -> ENCE, (m>0) ANCI -> ANCE,
        (m>0) IZER -> IZE, (m>0) ABLI -> ABLE, (m>0) ALLI -> AL, (m>0) ENTLI -> ENT,
        (m>0) ELI -> E, (m>0) OUSLI -> OUS, (m>0) IZATION -> IZE, (m>0) ATION -> ATE,
        (m>0) ATOR -> ATE, (m>0) ALISM -> AL, (m>0) IVENESS -> IVE, (m>0) FULNESS -> FUL,
        (m>0) OUSNESS -> OUS, (m>0) ALITI -> AL, (m>0) IVITI -> IVE, (m>0) BILITI -> BLE
        """
        rules = [
            ('ational', 'ate'),
            ('tional', 'tion'),
            ('enci', 'ence'),
            ('anci', 'ance'),
            ('izer', 'ize'),
            ('abli', 'able'),
            ('alli', 'al'),
            ('entli', 'ent'),
            ('eli', 'e'),
            ('ousli', 'ous'),
            ('ization', 'ize'),
            ('ation', 'ate'),
            ('ator', 'ate'),
            ('alism', 'al'),
            ('iveness', 'ive'),
            ('fulness', 'ful'),
            ('ousness', 'ous'),
            ('aliti', 'al'),
            ('iviti', 'ive'),
            ('biliti', 'ble')
        ]
        #sorting the rules by suffix length (descending) to avoid overlapping suffix problems.
        rules = sorted(rules, key=lambda rule: len(rule[0]), reverse=True)

        for suffix, replacement in rules:
            if word.endswith(suffix):
                stem = word[:-len(suffix)]
                if self.measure(stem) > 0:
                    return stem + replacement
        return word

    def step_3(self,word: str) -> str:
        """ Step 3 of the Porter Stemming Algorithm.
        (m>0) ICATE -> IC, (m>0) ATIVE -> (delete), (m>0) ALIZE -> AL, (m>0) ICITI -> IC,
        (m>0) ICAL -> IC, (m>0) FUL -> (delete), (m>0) NESS -> (delete)
        """
        rules = [
            ('icate', 'ic'),
            ('ative', ''),
            ('alize', 'al'),
            ('iciti', 'ic'),
            ('ical', 'ic'),
            ('ful', ''),
            ('ness', '')
        ]
        for suffix, replacement in rules:
            if word.endswith(suffix):
                stem = word[:-len(suffix)]
                if self.measure(stem) > 0:
                    return stem + replacement
        return word

    def step_4(self,word: str) -> str:
        """ Step 4 of the Porter Stemming Algorithm.
        (m>1) AL -> (delete), (m>1) ANCE -> (delete), (m>1) ENCE -> (delete), (m>1) ER -> (delete),
        (m>1) IC -> (delete), (m>1) ABLE -> (delete), (m>1) IBLE -> (delete), (m>1) ANT -> (delete),
        (m>1) EMENT -> (delete), (m>1) MENT -> (delete), (m>1) ENT -> (delete), (m>1) ION -> (delete),
        (m>1) OU -> (delete), (m>1) ISM -> (delete), (m>1) ATE -> (delete), (m>1) ITI -> (delete),
        (m>1) OUS -> (delete), (m>1) IVE -> (delete), (m>1) IZE -> (delete)
        """
        suffixes = [
            'al', 'ance', 'ence', 'er', 'ic', 'able', 'ible', 'ant',
            'ement', 'ment', 'ent', 'ou', 'ism', 'ate',
            'iti', 'ous', 'ive', 'ize'
        ]
        for suffix in suffixes:
            if word.endswith(suffix):
                stem = word[:-len(suffix)]
                if self.measure(stem) > 1:
                    return stem
                return word
            
        if word.endswith('ion'): # special case for 'ion' suffix it requires the stem to end with 's' or 't'
            stem = word[:-3]
            if self.measure(stem) > 1 and (stem.endswith('s') or stem.endswith('t')):
                return stem
            
        return word

    def step_5a(self,word: str) -> str:
        """ Step 5a of the Porter Stemming Algorithm.
        (m>1) E -> (delete), (m=1 and not *o) E -> (delete)
        """
        if word.endswith('e'):
            stem = word[:-1]
            m = self.measure(stem)
            if m > 1 or (m == 1 and not self.ends_with_cvc(stem)):
                return stem
        return word

    def step_5b(self,word: str) -> str:
        """ Step 5b of the Porter Stemming Algorithm.
        (m>1 and *d and *L) -> (delete)
        """
        if self.measure(word) > 1 and self.ends_with_double_consonant(word) and word.endswith('l'):
            return word[:-1]
        return word
_STEMMER = PorterStemmer()

@register_step("stem")
@requires_str
def stem(text: str) -> str:
    """Stem every word in the text using the Porter (1980) algorithm.

    Args:
        text (str): The input text to stem.

    Returns:
        str: The stemmed words joined by single spaces.
    
    Example:
        >>> stem("running ponies")
        'run poni'
    """
    return " ".join(_STEMMER.stem(token) for token in word_tokenize(text))