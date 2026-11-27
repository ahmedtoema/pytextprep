import unittest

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


class TestCleaning(unittest.TestCase):

    # 1. lowercase
    def test_lowercase(self):
        self.assertEqual(lowercase("HELLO World"), "hello world")

    # 2. normalize_whitespace
    def test_normalize_whitespace(self):
        self.assertEqual(
            normalize_whitespace("  Hello    World  "),
            "Hello World"
        )

    # 3. remove_urls
    def test_remove_urls(self):
        self.assertEqual(
            remove_urls("go to https://a.io/x?y=1."),
            "go to ."
        )
    def test_remove_urls_uppercase(self):
        self.assertEqual(remove_urls("Visit HTTPS://a.io NOW"), "Visit NOW")
        self.assertEqual(remove_urls("WWW.ITI.GOV.EG now"), "now")
        
    def test_remove_invalid_url(self):
        self.assertEqual(
            remove_urls("not a url: http:/broken"),
            "not a url: http:/broken"
        )

    def test_remove_urls_with_replacement(self):
        self.assertEqual(
            remove_urls("Visit https://example.com", replace_with="[URL]"),
            "Visit [URL]"
        )

    # 4. remove_emails
    def test_remove_emails(self):
        self.assertEqual(
            remove_emails("write to ali@iti.gov.eg today"),
            "write to today"
        )

    def test_remove_emails_with_replacement(self):
        self.assertEqual(
            remove_emails("Contact a@example.com", replace_with="[EMAIL]"),
            "Contact [EMAIL]"
        )

    # 5. remove_punctuation
    def test_remove_punctuation(self):
        self.assertEqual(
            remove_punctuation("rock'n'roll!!"),
            "rocknroll"
        )

    def test_remove_punctuation_keep_emojis(self):
        self.assertEqual(
            remove_punctuation("Hello! 😊", keep_emojis=True),
            "Hello 😊"
        )

    def test_remove_punctuation_remove_symbols(self):
        self.assertEqual(
            remove_punctuation("Hello! 😊", keep_emojis=False),
            "Hello"
        )

    # 6. normalize_repeating_chars
    def test_normalize_repeating_chars(self):
        self.assertEqual(
            normalize_repeating_chars("good book"),
            "good book"
        )

    def test_normalize_repeating_chars_keep_two(self):
        self.assertEqual(
            normalize_repeating_chars("sooo", keep=2),
            "soo"
        )

    def test_normalize_repeating_chars_invalid_keep(self):
        with self.assertRaises(ValueError):
            normalize_repeating_chars("sooo", keep=0)

  
    # Edge cases: empty strings
    def test_empty_string(self):
        functions = [
            lowercase,
            normalize_whitespace,
            remove_urls,
            remove_emails,
            remove_punctuation,
            normalize_repeating_chars,
            remove_mentions,
            remove_digits,
        ]

        for func in functions:
            with self.subTest(function=func.__name__):
                self.assertEqual(func(""), "")

    def test_lowercase_casefold(self):
        self.assertEqual(lowercase("Straße"), "strasse")

    def test_remove_urls_www(self):
        self.assertEqual(remove_urls("see www.iti.gov.eg/courses, now"), "see , now")

    def test_remove_emails_after_colon(self):
        self.assertEqual(remove_emails("mail me: a.b@iti.gov.eg"), "mail me:")

    def test_remove_punctuation_spec(self):
        self.assertEqual(
            remove_punctuation("stop-words, don't!! 😊"), "stop words dont 😊"
        )
        self.assertEqual(
            remove_punctuation("stop-words, don't!! 😊", keep_emojis=False),
            "stop words dont",
        )

    # remove_mentions
    def test_remove_mentions_spec(self):
        self.assertEqual(remove_mentions("thanks @iti_student!"), "thanks !")

    def test_remove_mentions_keeps_emails(self):
        self.assertEqual(
            remove_mentions("write to ali@iti.gov.eg"), "write to ali@iti.gov.eg"
        )

    def test_remove_mentions_multiple(self):
        self.assertEqual(remove_mentions("@ali and @sara_2 said hi"), "and said hi")

    # remove_digits
    def test_remove_digits_spec(self):
        self.assertEqual(remove_digits("Room 101B"), "Room B")

    def test_remove_digits_inside_word(self):
        self.assertEqual(remove_digits("abc123def"), "abc def")

    def test_remove_digits_arabic_indic(self):
        self.assertEqual(remove_digits("عام ٢٠٢٦ year"), "عام year")

    # Edge cases: invalid input types
    def test_invalid_input_types(self):
        functions = [
            lowercase,
            normalize_whitespace,
            remove_urls,
            remove_emails,
            remove_punctuation,
            normalize_repeating_chars,
            remove_mentions,
            remove_digits,
        ]

        invalid_inputs = [
            (None, "NoneType"),
            (42, "int"),
        ]

        for func in functions:
            for value, expected_type in invalid_inputs:
                with self.subTest(
                    function=func.__name__,
                    value=value
                ):
                    with self.assertRaisesRegex(
                        TypeError,
                        f"expected str, got {expected_type}"
                    ):
                        func(value)


if __name__ == "__main__":
    unittest.main()
