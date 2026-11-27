import unittest

from pytextprep.steps.arabic import normalize_arabic


class TestNormalizeArabic(unittest.TestCase):

    def test_hamza_and_diacritics(self):
        self.assertEqual(normalize_arabic("أَحْمَد"), "احمد")

    def test_spec_examples(self):
        self.assertEqual(normalize_arabic("مُحَمَّدٌ"), "محمد")
        self.assertEqual(normalize_arabic("أحمد"), "احمد")
        self.assertEqual(normalize_arabic("كبيـــر"), "كبير")

    def test_taa_marbuta_default_unchanged(self):
        self.assertEqual(normalize_arabic("مدرسة"), "مدرسة")

    def test_taa_marbuta_option(self):
        self.assertEqual(normalize_arabic("مدرسة", taa_marbuta=True), "مدرسه")

    def test_alef_maqsura_and_variants(self):
        self.assertEqual(normalize_arabic("ى إ آ"), "ي ا ا")

    def test_dagger_alef_removed(self):
        self.assertEqual(normalize_arabic("هٰذا"), "هذا")

    def test_empty_string(self):
        self.assertEqual(normalize_arabic(""), "")

    def test_invalid_input_types(self):
        for invalid_input in [None, 42]:
            with self.subTest(value=invalid_input):
                with self.assertRaisesRegex(
                    TypeError, f"expected str, got {type(invalid_input).__name__}"
                ):
                    normalize_arabic(invalid_input)


if __name__ == "__main__":
    unittest.main()