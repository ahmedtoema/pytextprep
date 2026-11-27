"""Step registry: maps step names to functions so Pipeline can look them up."""
import difflib
from pytextprep.exceptions import UnknownStepError

# Dictionary: step name -> function
STEP_REGISTRY = {}

def register_step(name: str):
    """Register the decorated function as a pipeline step called ``name``.

    Args:
        name: The name used to refer to the step in a Pipeline.

    Returns:
        A decorator that stores the function in the registry unchanged.

    Example:
        >>> @register_step("shout")
        ... def shout(text: str) -> str:
        ...     return text.upper()
        >>> get_step("shout")("hi")
        'HI'
    """
    def decorator(func):
        STEP_REGISTRY[name] = func
        return func
    return decorator


def get_step(name: str):
    """Return the step registered as ``name``.

    Args:
        name: The registered step name.

    Raises:
        UnknownStepError: If no step has that name; suggests the closest match.

    Example:
        >>> get_step("lowercase").__name__
        'lowercase'
    """

    if name in STEP_REGISTRY:
        return STEP_REGISTRY[name]

    matches = difflib.get_close_matches(
        name,
        available_steps(),
        n=1,
        cutoff=0.6
    )

    if matches:
        raise UnknownStepError(f"'{name}' is not a step. Did you mean '{matches[0]}'?")
    
    raise UnknownStepError(f"'{name}' is not a step.")

def available_steps() -> list[str]:
    """Return the names of all registered steps.

    Example:
        >>> "remove_urls" in available_steps()
        True
    """
    return list(STEP_REGISTRY.keys())
