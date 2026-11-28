"""Step-by-step tracing of a Pipeline run.

Example:
    >>> from pytextprep import Pipeline
    >>> print(Pipeline([("remove_urls", {}), ("lowercase", {})]).explain("See https://a.io NOW"))
    (input)      'See https://a.io NOW'
    remove_urls  'See NOW'
                 -https://a.io
    lowercase    'see now'
                 -See -NOW +see +now
"""

import difflib


def _word_diff(before: str, after: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Return (removed_words, added_words) between two texts."""
    old, new = before.split(), after.split()
    removed: list[str] = []
    added: list[str] = []
    matcher = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag in ("delete", "replace"):
            removed.extend(old[i1:i2])
        if tag in ("insert", "replace"):
            added.extend(new[j1:j2])
    return tuple(removed), tuple(added)

class StepTrace:
    """What one pipeline step did to the text (read-only)."""

    def __init__(self, step: str, params: dict, before: str, after: str) -> None:
        self._step = step
        self._params = params
        self._before = before
        self._after = after
        self._diff: tuple[tuple[str, ...], tuple[str, ...]] | None = None

    def _get_diff(self) -> tuple[tuple[str, ...], tuple[str, ...]]:
        """Compute the word diff once, the first time it is needed."""
        if self._diff is None:
            self._diff = _word_diff(self._before, self._after)
        return self._diff

    @property
    def step(self) -> str:
        """Return the step name."""
        return self._step

    @property
    def params(self) -> dict:
        """Return the parameters the step was called with."""
        return self._params

    @property
    def before(self) -> str:
        """Return the text before this step."""
        return self._before

    @property
    def after(self) -> str:
        """Return the text after this step."""
        return self._after

    @property
    def removed(self) -> tuple[str, ...]:
        """Return the words this step removed."""
        return self._get_diff()[0]

    @property
    def added(self) -> tuple[str, ...]:
        """Return the words this step added."""
        return self._get_diff()[1]

    @property
    def changed(self) -> bool:
        """Return True if the step changed the text at all."""
        return self._before != self._after

    @property
    def summary(self) -> str:
        """Return the word changes as text, e.g. '-don't +do +not'."""
        if not self.changed:
            return "(no change)"
        words = [f"-{w}" for w in self.removed] + [f"+{w}" for w in self.added]
        return " ".join(words) if words else "(whitespace only)"

    def __repr__(self) -> str:
        """Return e.g. StepTrace('lowercase', 'Hi' -> 'hi')."""
        return f"StepTrace({self._step!r}, {self._before!r} -> {self._after!r})"


class Trace:
    """The full record of one Pipeline run: the input and every step (read-only)."""

    def __init__(self, text: str, steps: tuple[StepTrace, ...]) -> None:
        self._text = text
        self._steps = steps

    @property
    def text(self) -> str:
        """Return the original input text."""
        return self._text

    @property
    def steps(self) -> tuple[StepTrace, ...]:
        """Return one StepTrace per pipeline step, in order."""
        return self._steps

    @property
    def output(self) -> str:
        """Return the final text (the same as Pipeline.transform)."""
        return self._steps[-1].after if self._steps else self._text

    def __str__(self) -> str:
        """Return a readable table with one block per step."""
        width = max([len("(input)")] + [len(s.step) for s in self._steps])
        lines = [f"{'(input)':<{width}}  {self._text!r}"]
        for s in self._steps:
            lines.append(f"{s.step:<{width}}  {s.after!r}")
            lines.append(f"{'':<{width}}  {s.summary}")
        return "\n".join(lines)

    def __repr__(self) -> str:
        """Return e.g. Trace(2 steps, 'See NOW' -> 'see now')."""
        return f"Trace({len(self._steps)} steps, {self._text!r} -> {self.output!r})"