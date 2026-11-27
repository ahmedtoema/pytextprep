import unittest

from pytextprep.steps.morphology import stem, PorterStemmer


class TestPorterStemmer(unittest.TestCase):

    def setUp(self):
        self.stemmer = PorterStemmer()


    def test_basic_stemming(self):
        test_cases = {
            "caresses": "caress",
            "ponies": "poni",
            "ties": "ti",
            "cats": "cat",
            "running": "run",
            "agreed": "agre",
            "motoring": "motor",
            "relational": "relat",
            "studies": "studi",
            "connected":"connect"
        }

        for word, expected in test_cases.items():
            with self.subTest(word=word):
                self.assertEqual(stem(word), expected)

    def test_lowercase_conversion(self):
        self.assertEqual(stem("RUNNING"), "run")

    def test_short_words(self):
        self.assertEqual(stem("go"), "go")
        self.assertEqual(stem("a"), "a")

    def test_empty_string(self):
        self.assertEqual(stem(""), "")

    def test_invalid_input_types(self):
        for invalid_input in [None, 42]:
            with self.subTest(value=invalid_input):
                with self.assertRaisesRegex(
                    TypeError,
                    f"expected str, got {type(invalid_input).__name__}"
                ):
                    stem(invalid_input)
    def test_sentence_is_stemmed_word_by_word(self):
        self.assertEqual(stem("running dogs"), "run dog")

class TestPorterHelpers(unittest.TestCase):

    def setUp(self):
        self.stemmer = PorterStemmer()

    def test_is_consonant(self):
        self.assertTrue(self.stemmer.is_consonant("cat", 0))
        self.assertFalse(self.stemmer.is_consonant("cat", 1))

    def test_y_as_consonant(self):
        self.assertTrue(self.stemmer.is_consonant("boy", 2))

    def test_y_as_vowel(self):
        self.assertFalse(self.stemmer.is_consonant("by", 1))

    def test_measure(self):
        self.assertEqual(self.stemmer.measure("trouble"), 1)
        self.assertEqual(self.stemmer.measure("tree"), 0)

    def test_contains_vowel(self):
        self.assertTrue(self.stemmer.contains_vowel("cat"))
        self.assertFalse(self.stemmer.contains_vowel("wc"))

    def test_ends_with_double_consonant(self):
        self.assertTrue(self.stemmer.ends_with_double_consonant("fall"))
        self.assertFalse(self.stemmer.ends_with_double_consonant("cat"))

    def test_ends_with_cvc(self):
        self.assertTrue(self.stemmer.ends_with_cvc("cat"))
        self.assertFalse(self.stemmer.ends_with_cvc("box"))
        self.assertFalse(self.stemmer.ends_with_cvc("boy"))

    def test_replace_suffix_if_measure(self):
        self.assertEqual(
            self.stemmer.replace_suffix_if_measure(
                "relational", "ational", "ate", 0
            ),
            "relate"
        )

        self.assertEqual(
            self.stemmer.replace_suffix_if_measure(
                "cat", "at", "ate", 1
            ),
            "cat"
        )


if __name__ == "__main__":
    unittest.main()
