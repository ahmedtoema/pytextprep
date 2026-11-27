"""Input validation decorators shared by every public step."""
from functools import wraps

def _check_str(text: object) -> None:
    """Raise TypeError if text is not a str."""
    if not isinstance(text, str):
        raise TypeError(f"expected str, got {type(text).__name__}")

def requires_str(func):
    """Validate string input.

    Args:
        func: The function to be decorated.

    Raises:
        TypeError: If the first argument is not a string.

    Returns:
        A wrapped function that validates the input before execution.
    Returns an empty string if the input is empty.
    """
    @wraps(func)
    def wrapper(text, *args, **kwargs):
        _check_str(text)

        if not text:
            return ""

        return func(text, *args, **kwargs)

    return wrapper


def requires_str_list(func):
    """Validate string input for functions returning lists."""

    @wraps(func)
    def wrapper(text, *args, **kwargs):
        _check_str(text)

        if not text:
            return []

        return func(text, *args, **kwargs)

    return wrapper