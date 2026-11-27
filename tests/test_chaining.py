import unittest

from pytextprep import Pipeline, Text, register_step


class TestText(unittest.TestCase):

    def test_spec_example(self):
        result = Text("Visit HTTPS://a.io NOW").remove_urls().lowercase().value
        self.assertEqual(result, "visit now")

    def test_params_are_passed_to_step(self):
        result = Text("Hi 😊!!").remove_punctuation(keep_emojis=False).value
        self.assertEqual(result, "Hi")

    def test_same_result_as_pipeline(self):
        raw = "I don't like spam emails! Visit https://test.com right NOW."
        chained = (
            Text(raw)
            .remove_urls()
            .expand_contractions()
            .remove_punctuation(keep_emojis=False)
            .remove_stopwords(custom_words=["check"])
            .lowercase()
            .value
        )
        pipeline = Pipeline([
            ("remove_urls", {}),
            ("expand_contractions", {}),
            ("remove_punctuation", {"keep_emojis": False}),
            ("remove_stopwords", {"custom_words": ["check"]}),
            ("lowercase", {}),
        ])
        self.assertEqual(chained, pipeline.transform(raw))

    def test_original_is_not_changed(self):
        original = Text("HELLO")
        original.lowercase()
        self.assertEqual(original.value, "HELLO")

    def test_unknown_method_suggests_step(self):
        with self.assertRaisesRegex(AttributeError, "Did you mean 'remove_urls'"):
            Text("x").remove_url()
        self.assertFalse(hasattr(Text("x"), "not_a_step"))

    def test_non_str_raises_type_error(self):
        with self.assertRaisesRegex(TypeError, "expected str, got int"):
            Text(42)

    def test_empty_string(self):
        self.assertEqual(Text("").lowercase().remove_urls().value, "")

    def test_new_step_is_chainable_automatically(self):
        from pytextprep.registry import STEP_REGISTRY

        @register_step("test_shout")
        def shout(text: str) -> str:
            return text.upper()

        try:
            self.assertEqual(Text("hi").test_shout().value, "HI")
        finally:
            del STEP_REGISTRY["test_shout"]

    def test_repr_and_str(self):
        self.assertEqual(repr(Text("hi")), "Text('hi')")
        self.assertEqual(str(Text("hi")), "hi")

    def test_dir_lists_steps(self):
        self.assertIn("remove_urls", dir(Text("x")))


if __name__ == "__main__":
    unittest.main()