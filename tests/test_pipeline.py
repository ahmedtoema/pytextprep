import unittest

import pytextprep 
from pytextprep import (
    Pipeline,
    available_steps,
    get_step,
    register_step,                     
    remove_urls,
    remove_punctuation,
    normalize_repeating_chars,
)
from pytextprep.exceptions import (
    PyTextPrepError,                   
    UnknownStepError,
    InvalidStepParamsError,
)
class TestPipeline(unittest.TestCase):

    def test_empty_pipeline(self):
        pipeline = Pipeline([])
        self.assertEqual(pipeline.transform("Hello World"), "Hello World")

    def test_single_step(self):
        pipeline = Pipeline([
            ("lowercase", {})
        ])
        self.assertEqual(pipeline.transform("HELLO WORLD"), "hello world")

    def test_multiple_steps(self):
        pipeline = Pipeline([
            ("lowercase", {}),
            ("normalize_whitespace", {})
        ])
        self.assertEqual(
            pipeline.transform("  HELLO    WORLD  "),
            "hello world"
        )

    def test_unknown_step(self):
        with self.assertRaises(UnknownStepError):
            Pipeline([("lowercas", {})])

    def test_invalid_parameter(self):
        with self.assertRaises(InvalidStepParamsError):
            Pipeline([
                ("lowercase", {"unknown_param": True})
            ])

    def test_text_parameter_is_reserved(self):
        with self.assertRaises(InvalidStepParamsError):
            Pipeline([
                ("lowercase", {"text": "hello"})
            ])

    def test_transform_returns_tokens(self):
        pipeline = Pipeline([
            ("lowercase", {})
        ])
        self.assertEqual(
            pipeline.transform("HELLO WORLD", return_tokens=True),
            ["hello", "world"]
        )

    def test_transform_batch(self):
        pipeline = Pipeline([
            ("lowercase", {})
        ])
        self.assertEqual(
            pipeline.transform_batch(["HELLO", "WORLD"]),
            ["hello", "world"]
        )

    def test_transform_batch_returns_tokens(self):
        pipeline = Pipeline([
            ("lowercase", {})
        ])
        self.assertEqual(
            pipeline.transform_batch(
                ["HELLO WORLD", "GOOD MORNING"],
                return_tokens=True
            ),
            [["hello", "world"], ["good", "morning"]]
        )

    def test_steps_property_returns_copy(self):
        pipeline = Pipeline([
            ("lowercase", {})
        ])

        steps = pipeline.steps
        steps.clear()

        self.assertEqual(
            pipeline.steps,
            [("lowercase", {})]
        )

    def test_repr(self):
        pipeline = Pipeline([
            ("lowercase", {})
        ])
        self.assertEqual(
            repr(pipeline),
            "Pipeline(steps=[('lowercase', {})])"
        )

    def test_pipeline_does_not_change_original_input_list(self):
        steps = [("lowercase", {})]
        pipeline = Pipeline(steps)

        steps.clear()

        self.assertEqual(
            pipeline.steps,
            [("lowercase", {})]
        )
        # Edge case 12
    def test_empty_pipeline_keeps_spaces(self):
        self.assertEqual(Pipeline([]).transform("  Hi  "), "  Hi  ")

    # Edge case 13: check the exact message, not just the type
    def test_unknown_step_message(self):
        with self.assertRaises(UnknownStepError) as ctx:
            Pipeline([("remove_url", {})])
        self.assertEqual(
            str(ctx.exception),
            "'remove_url' is not a step. Did you mean 'remove_urls'?",
        )

    def test_invalid_param_message(self):
        with self.assertRaises(InvalidStepParamsError) as ctx:
            Pipeline([("remove_punctuation", {"keep_emoji": False})])
        self.assertEqual(
            str(ctx.exception),
            "remove_punctuation() got an unexpected parameter 'keep_emoji'",
        )

    # Edge case 14
    def test_transform_batch_with_empty_string(self):
        result = Pipeline([("lowercase", {})]).transform_batch(["a", "", "b"])
        self.assertEqual(result, ["a", "", "b"])

    # Edge case 15
    def test_transform_twice_is_identical(self):
        pipeline = Pipeline([
            ("remove_stopwords", {"custom_words": ["check"]}),
            ("lowercase", {}),
        ])
        text = "Check THIS is not a test"
        self.assertEqual(pipeline.transform(text), pipeline.transform(text))

    def test_malformed_steps_raise_type_error(self):
        for bad in ["lowercase", None, [("lowercase",)], [("lowercase", None)]]:
            with self.subTest(steps=bad):
                with self.assertRaises(TypeError):
                    Pipeline(bad)
                    
    def test_register_custom_step(self):
        from pytextprep.registry import STEP_REGISTRY

        @register_step("_test_reverse")
        def _reverse(text: str) -> str:
            return text[::-1]

        try:
            self.assertEqual(Pipeline([("_test_reverse", {})]).transform("abc"), "cba")
        finally:
            del STEP_REGISTRY["_test_reverse"]

    def test_errors_share_base_class(self):
        self.assertTrue(issubclass(UnknownStepError, PyTextPrepError))
        self.assertTrue(issubclass(InvalidStepParamsError, PyTextPrepError))

    def test_version_is_defined(self):
        self.assertEqual(pytextprep.__version__, "0.1.0")



class TestEveryStep(unittest.TestCase):
    """Edge cases 1 and 2 for every registered step, read from the registry."""

    def test_every_step_rules(self):
        for name in available_steps():
            func = get_step(name)
            with self.subTest(step=name):
                self.assertEqual(func(""), "")
                for bad in (None, 42, [], b"x"):
                    with self.assertRaisesRegex(
                        TypeError, f"expected str, got {type(bad).__name__}"
                    ):
                        func(bad)


class TestSpecExamples(unittest.TestCase):
    """Usage examples from the spec, as integration tests."""

    def test_example_1(self):
        raw_input = "   Check out https://example.com!! I looove NLP #2026 😊...   "
        step1 = remove_urls(raw_input)
        step2 = remove_punctuation(step1)
        step3 = normalize_repeating_chars(step2)
        self.assertEqual(step1, "Check out !! I looove NLP #2026 😊...")
        self.assertEqual(step2, "Check out I looove NLP 2026 😊")
        self.assertEqual(step3, "Check out I love NLP 2026 😊")

    def test_example_2_without_lemmatize(self):
        pipeline = Pipeline([
            ("remove_urls", {}),
            ("expand_contractions", {}),
            ("remove_punctuation", {"keep_emojis": False}),
            ("remove_stopwords", {"custom_words": ["check"]}),
            ("lowercase", {}),
        ])
        raw_text = "I don't like spam emails! Visit https://test.com right NOW."
        self.assertEqual(
            pipeline.transform(raw_text), "not like spam emails visit right"
        )

    def test_example_3_arabic(self):
        arabic = Pipeline([("normalize_arabic", {}), ("remove_punctuation", {})])
        self.assertEqual(
            arabic.transform("أَهْلاً بِكُم في الـــمـعهد!!"), "اهلا بكم في المعهد"
        )

if __name__ == "__main__":
    unittest.main()
