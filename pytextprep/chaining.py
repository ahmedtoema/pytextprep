"""method chaining over every registered step.

Example:
    >>> Text("Visit HTTPS://a.io NOW").remove_urls().lowercase().value
    'visit now'
"""

from functools import wraps
from pytextprep.exceptions import UnknownStepError
from pytextprep.registry import available_steps, get_step
from pytextprep.validators import _check_str


class Text:
    """Immutable text wrapper whose methods are the registered steps.

    Each method runs one step and returns a new Text, so calls can be
    chained. Steps are looked up in the registry, so any step registered
    with @register_step is available as a method automatically.

    Example:
        >>> Text("I looove NLP!!").remove_punctuation().normalize_repeating_chars().value
        'I love NLP'
    """

    def __init__(self, value: str) -> None:
        _check_str(value)
        self._value = value

    @property
    def value(self) -> str:
        """Return the current text."""
        return self._value

    def __getattr__(self, name: str)  :
        """Turn a registered step name into a chainable method."""
        if name.startswith("_"):
            raise AttributeError(name)

        try:
            step = get_step(name)
        except UnknownStepError as error:
            raise AttributeError(str(error)) from None

        @wraps(step)
        def method(*args, **params) -> "Text":
            return Text(step(self._value, *args, **params))

        return method

    def __dir__(self) -> list[str]:
        """Include step names so tab-completion lists them."""
        return sorted(set(super().__dir__()) | set(available_steps()))

    def __repr__(self) -> str:
        """Return e.g. Text('hello')."""
        return f"Text({self._value!r})"

    def __str__(self) -> str:
        """Return the plain text, so print(Text(...)) shows the text."""
        return self._value