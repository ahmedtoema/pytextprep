import unittest

from pytextprep.steps.cleaning import (
    lowercase,
    normalize_whitespace,
    remove_urls,
    remove_emails,
    remove_punctuation,
    normalize_repeating_chars,
    remove_mentions,
    remove_digits,
)

CLEANING_FUNCTIONS = [
    lowercase,
    normalize_whitespace,
    remove_urls,
    remove_emails,
    remove_punctuation,
    normalize_repeating_chars,
    remove_mentions,
    remove_digits,
]


class TestLowercase(unittest.TestCase):

    def test_lowercase(self):
        self.assertEqual(lowercase("HELLO World"), "hello world")

    def test_spec_example(self):
        self.assertEqual(lowercase("NLP Rocks"), "nlp rocks")

    def test_casefold(self):
        self.assertEqual(lowercase("Straße"), "strasse")


class TestNormalizeWhitespace(unittest.TestCase):

    def test_collapses_spaces_and_strips(self):
        self.assertEqual(normalize_whitespace("  Hello    World  "), "Hello World")

    def test_spec_example(self):
        self.assertEqual(normalize_whitespace("  a\t\tb\n c "), "a b c")


class TestRemoveUrls(unittest.TestCase):

    def test_trailing_punctuation_stays(self):
        # Edge case 3
        self.assertEqual(remove_urls("go to https://a.io/x?y=1."), "go to .")

    def test_www(self):
        self.assertEqual(remove_urls("see www.iti.gov.eg/courses, now"), "see , now")

    def test_uppercase(self):
        self.assertEqual(remove_urls("Visit HTTPS://a.io NOW"), "Visit NOW")
        self.assertEqual(remove_urls("WWW.ITI.GOV.EG now"), "now")

    def test_invalid_url_unchanged(self):
        # Edge case 4
        self.assertEqual(
            remove_urls("not a url: http:/broken"), "not a url: http:/broken"
        )

    def test_replace_with(self):
        self.assertEqual(
            remove_urls("Visit https://example.com", replace_with="[URL]"),
            "Visit [URL]",
        )


class TestRemoveEmails(unittest.TestCase):

    def test_middle_of_sentence(self):
        # Edge case 5
        self.assertEqual(remove_emails("write to ali@iti.gov.eg today"), "write to today")

    def test_after_colon(self):
        self.assertEqual(remove_emails("mail me: a.b@iti.gov.eg"), "mail me:")

    def test_replace_with(self):
        self.assertEqual(
            remove_emails("Contact a@example.com", replace_with="[EMAIL]"),
            "Contact [EMAIL]",
        )


class TestRemovePunctuation(unittest.TestCase):

    def test_apostrophes_are_deleted(self):
        # Edge case 11
        self.assertEqual(remove_punctuation("rock'n'roll!!"), "rocknroll")

    def test_spec_examples(self):
        self.assertEqual(
            remove_punctuation("stop-words, don't!! 😊"), "stop words dont 😊"
        )
        self.assertEqual(
            remove_punctuation("stop-words, don't!! 😊", keep_emojis=False),
            "stop words dont",
        )

    def test_keep_emojis(self):
        self.assertEqual(remove_punctuation("Hello! 😊", keep_emojis=True), "Hello 😊")

    def test_remove_emojis(self):
        self.assertEqual(remove_punctuation("Hello! 😊", keep_emojis=False), "Hello")


class TestNormalizeRepeatingChars(unittest.TestCase):

    def test_spec_example(self):
        self.assertEqual(
            normalize_repeating_chars("I looove it, sooo good"), "I love it, so good"
        )

    def test_doubles_are_kept(self):
        # Edge case 6
        self.assertEqual(normalize_repeating_chars("good book"), "good book")

    def test_keep_two(self):
        # Edge case 7
        self.assertEqual(normalize_repeating_chars("sooo", keep=2), "soo")

    def test_invalid_keep(self):
        with self.assertRaises(ValueError):
            normalize_repeating_chars("sooo", keep=0)


class TestRemoveMentions(unittest.TestCase):

    def test_spec_example(self):
        self.assertEqual(remove_mentions("thanks @iti_student!"), "thanks !")

    def test_keeps_emails(self):
        self.assertEqual(
            remove_mentions("write to ali@iti.gov.eg"), "write to ali@iti.gov.eg"
        )

    def test_multiple(self):
        self.assertEqual(remove_mentions("@ali and @sara_2 said hi"), "and said hi")


class TestRemoveDigits(unittest.TestCase):

    def test_spec_example(self):
        self.assertEqual(remove_digits("Room 101B"), "Room B")

    def test_inside_word(self):
        self.assertEqual(remove_digits("abc123def"), "abc def")

    def test_arabic_indic(self):
        self.assertEqual(remove_digits("عام ٢٠٢٦ year"), "عام year")


class TestCleaningEdgeCases(unittest.TestCase):
    """Edge cases 1 and 2 for every function in cleaning.py."""

    def test_empty_string(self):
        for func in CLEANING_FUNCTIONS:
            with self.subTest(function=func.__name__):
                self.assertEqual(func(""), "")

    def test_invalid_input_types(self):
        for func in CLEANING_FUNCTIONS:
            for value in (None, 42):
                with self.subTest(function=func.__name__, value=value):
                    with self.assertRaisesRegex(
                        TypeError, f"expected str, got {type(value).__name__}"
                    ):
                        func(value)


if __name__ == "__main__":
    unittest.main()
