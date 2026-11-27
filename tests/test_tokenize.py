import unittest

from pytextprep.steps.tokenize import word_tokenize, sent_tokenize


class TestWordTokenize(unittest.TestCase):

    def test_basic_tokenization(self):
        self.assertEqual(
            word_tokenize("Hello world"),
            ["Hello", "world"]
        )

    def test_punctuation(self):
        self.assertEqual(
            word_tokenize("Hello, world! How are you?"),
            ["Hello", "world", "How", "are", "you"]
        )

    def test_hyphenated_words(self):
        self.assertEqual(
            word_tokenize("State-of-the-art NLP"),
            ["State-of-the-art", "NLP"]
        )

    def test_contractions(self):
        self.assertEqual(
            word_tokenize("isn't it?"),
            ["isn't", "it"]
        )

    def test_numbers(self):
        self.assertEqual(
            word_tokenize("I have 42 apples"),
            ["I", "have", "42", "apples"]
        )

    def test_empty_string(self):
        self.assertEqual(word_tokenize(""), [])

    def test_invalid_input_types(self):
        for invalid_input in [None, 42]:
            with self.subTest(value=invalid_input):
                with self.assertRaisesRegex(
                    TypeError,
                    f"expected str, got {type(invalid_input).__name__}"
                ):
                    word_tokenize(invalid_input)

    def test_spec_example(self):
        self.assertEqual(
            word_tokenize("State-of-the-art NLP, isn't it?"),
            ["State-of-the-art", "NLP", "isn't", "it"],
        )


class TestSentTokenize(unittest.TestCase):

    def test_basic_sentences(self):
        self.assertEqual(
            sent_tokenize("Hello world. How are you? I'm fine!"),
            ["Hello world.", "How are you?", "I'm fine!"]
        )

    def test_decimal_numbers(self):
        self.assertEqual(
            sent_tokenize("Pi is 3.14. Use e.g. this one!"),
            ["Pi is 3.14.", "Use e.g. this one!"]
        )

    def test_abbreviations(self):
        self.assertEqual(
            sent_tokenize("Mr. Ali paid 3.5 EGP. It was cheap!"),
            ["Mr. Ali paid 3.5 EGP.", "It was cheap!"]
        )

    def test_multiple_spaces(self):
        self.assertEqual(
            sent_tokenize("Hello.   How are you?"),
            ["Hello.", "How are you?"]
        )

    def test_empty_string(self):
        self.assertEqual(sent_tokenize(""), [])

    def test_single_sentence(self):
        self.assertEqual(
            sent_tokenize("This is one sentence."),
            ["This is one sentence."]
        )

    def test_invalid_input_types(self):
        for invalid_input in [None, 42]:
            with self.subTest(value=invalid_input):
                with self.assertRaisesRegex(
                    TypeError,
                    f"expected str, got {type(invalid_input).__name__}"
                ):
                    sent_tokenize(invalid_input)

    def test_dr_abbreviation(self):
        self.assertEqual(
            sent_tokenize("Dr. Ali paid 3.5 EGP. It was cheap!"),
            ["Dr. Ali paid 3.5 EGP.", "It was cheap!"],
        )


if __name__ == "__main__":
    unittest.main()
