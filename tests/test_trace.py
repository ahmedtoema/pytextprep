import unittest

from pytextprep import Pipeline, StepTrace, Trace

RAW = "I don't like spam emails! Visit https://test.com right NOW."
STEPS = [
    ("remove_urls", {}),
    ("expand_contractions", {}),
    ("remove_punctuation", {"keep_emojis": False}),
    ("remove_stopwords", {"custom_words": ["check"]}),
    ("lowercase", {}),
]


class TestExplain(unittest.TestCase):

    def setUp(self):
        self.pipeline = Pipeline(STEPS)
        self.trace = self.pipeline.explain(RAW)

    def test_returns_trace_with_one_record_per_step(self):
        self.assertIsInstance(self.trace, Trace)
        self.assertEqual(len(self.trace.steps), len(STEPS))
        self.assertIsInstance(self.trace.steps[0], StepTrace)
        self.assertEqual([s.step for s in self.trace.steps], [name for name, _ in STEPS])

    def test_output_matches_transform(self):
        self.assertEqual(self.trace.output, self.pipeline.transform(RAW))

    def test_spec_trace(self):
        # The intermediate texts from the spec's Example 2 table
        self.assertEqual(
            [s.after for s in self.trace.steps],
            [
                "I don't like spam emails! Visit right NOW.",
                "I do not like spam emails! Visit right NOW.",
                "I do not like spam emails Visit right NOW",
                "not like spam emails Visit right",
                "not like spam emails visit right",
            ],
        )

    def test_each_step_starts_from_previous_output(self):
        self.assertEqual(self.trace.steps[0].before, RAW)
        for previous, current in zip(self.trace.steps, self.trace.steps[1:]):
            self.assertEqual(current.before, previous.after)

    def test_word_diff(self):
        contractions = self.trace.steps[1]
        self.assertEqual(contractions.removed, ("don't",))
        self.assertEqual(contractions.added, ("do", "not"))
        self.assertEqual(contractions.summary, "-don't +do +not")

    def test_diff_is_computed_lazily_and_cached(self):
        step = self.pipeline.explain(RAW).steps[1]
        self.assertIsNone(step._diff)                 # nothing computed yet
        first = step.removed                          # first read computes it
        self.assertIsNotNone(step._diff)
        self.assertIs(step.removed, first)            # second read reuses the cache

    def test_no_change_and_whitespace_only(self):
        trace = Pipeline([("lowercase", {}), ("normalize_whitespace", {})]).explain("a   b")
        self.assertFalse(trace.steps[0].changed)
        self.assertEqual(trace.steps[0].summary, "(no change)")
        self.assertEqual(trace.steps[1].summary, "(whitespace only)")

    def test_empty_pipeline(self):
        trace = Pipeline([]).explain("  Hi  ")
        self.assertEqual(trace.steps, ())
        self.assertEqual(trace.output, "  Hi  ")

    def test_str_table(self):
        text = str(Pipeline([("remove_urls", {}), ("lowercase", {})]).explain("See https://a.io NOW"))
        self.assertEqual(
            text.splitlines(),
            [
                "(input)      'See https://a.io NOW'",
                "remove_urls  'See NOW'",
                "             -https://a.io",
                "lowercase    'see now'",
                "             -See -NOW +see +now",
            ],
        )

    def test_trace_is_read_only(self):
        with self.assertRaises(AttributeError):
            self.trace.steps[0].after = "hacked"

    def test_params_are_copied(self):
        params = {"keep": 2}
        trace = Pipeline([("normalize_repeating_chars", params)]).explain("sooo")
        self.assertEqual(trace.steps[0].params, {"keep": 2})
        self.assertIsNot(trace.steps[0].params, params)

    def test_non_str_raises_type_error(self):
        for bad in (None, 42):
            with self.subTest(value=bad):
                with self.assertRaisesRegex(TypeError, "expected str"):
                    Pipeline([]).explain(bad)
                with self.assertRaisesRegex(TypeError, "expected str"):
                    Pipeline([]).transform(bad)


if __name__ == "__main__":
    unittest.main()