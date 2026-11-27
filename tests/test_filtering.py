import unittest

from pytextprep.steps.filtering import (
    remove_stopwords,
    expand_contractions,
)


class TestRemoveStopwords(unittest.TestCase):

    def test_remove_basic_stopwords(self):
        self.assertEqual(
            remove_stopwords("This is a good book"),
            "good book"
        )

    def test_case_insensitive(self):
        self.assertEqual(
            remove_stopwords("THE end"),
            "end"
        )

    def test_remove_custom_words(self):
        self.assertEqual(
            remove_stopwords("This is a good book", custom_words=["good"]),
            "book"
        )

    def test_remove_stopwords_and_custom_words(self):
        self.assertEqual(
            remove_stopwords(
                "This is a good book",
                custom_words=["good", "book"]
            ),
            ""
        )

    def test_extra_only_true(self):
        self.assertEqual(
            remove_stopwords(
                "This is a good book",
                custom_words=["good"],
                extra_only=True
            ),
            "This is a book"
        )

    def test_extra_only_without_custom_words(self):
        self.assertEqual(
            remove_stopwords(
                "This is a good book",
                extra_only=True
            ),
            "This is a good book"
        )

    def test_empty_custom_words(self):
        self.assertEqual(
            remove_stopwords("This is a good book", custom_words=[]),
            "good book"
        )

    def test_empty_string(self):
        self.assertEqual(remove_stopwords(""), "")

    def test_spec_example(self):
        self.assertEqual(remove_stopwords("This is not a good movie"), "not good movie")

    def test_negations_never_removed(self):
        self.assertEqual(remove_stopwords("not good", custom_words=["not"]), "not good")

    def test_custom_words_case_insensitive(self):
        self.assertEqual(remove_stopwords("Check this", custom_words=["CHECK"]), "")

    def test_custom_words_not_mutated(self):
        words = ["CHECK"]
        remove_stopwords("Check this", custom_words=words)
        self.assertEqual(words, ["CHECK"])


class TestExpandContractions(unittest.TestCase):

    def test_basic_contraction(self):
        self.assertEqual(
            expand_contractions("I'm happy"),
            "I am happy"
        )

    def test_curly_apostrophe(self):
        self.assertEqual(
            expand_contractions("They’re here"),
            "They are here"
        )

    def test_case_insensitive(self):
        self.assertEqual(
            expand_contractions("THEY'RE here"),
            "THEY ARE here"
        )
        
    def test_text_without_contractions(self):
        self.assertEqual(
            expand_contractions("Hello world"),
            "Hello world"
        )

    def test_empty_string(self):
        self.assertEqual(expand_contractions(""), "")
    def test_keeps_punctuation(self):
        self.assertEqual(
            expand_contractions("Don't worry, I'm here"), "Do not worry, I am here"
        )

    def test_irregular_contractions(self):
        self.assertEqual(expand_contractions("can't"), "cannot")
        self.assertEqual(expand_contractions("won't"), "will not")


class TestFilteringInvalidInputs(unittest.TestCase):

    def test_remove_stopwords_invalid_inputs(self):
        for invalid_input in [None, 42]:
            with self.subTest(value=invalid_input):
                with self.assertRaisesRegex(
                    TypeError,
                    f"expected str, got {type(invalid_input).__name__}"
                ):
                    remove_stopwords(invalid_input)

    def test_expand_contractions_invalid_inputs(self):
        for invalid_input in [None, 42]:
            with self.subTest(value=invalid_input):
                with self.assertRaisesRegex(
                    TypeError,
                    f"expected str, got {type(invalid_input).__name__}"
                ):
                    expand_contractions(invalid_input)


if __name__ == "__main__":
    unittest.main()
