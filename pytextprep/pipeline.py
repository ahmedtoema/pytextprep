"""Pipeline: run a sequence of registered steps over text."""
import inspect
from pytextprep.registry import get_step
from pytextprep.exceptions import InvalidStepParamsError
from copy import deepcopy

class Pipeline:
    """Chain registered steps and apply them to text in order.

    Steps are validated when the Pipeline is built, so a typo fails
    immediately instead of on the first transform() call.

    Example:
        >>> p = Pipeline([("lowercase", {}), ("remove_urls", {})])
        >>> p.transform("Visit HTTPS://a.io NOW")
        'visit now'
    """
    def __init__(self, steps: list[tuple[str, dict]]) -> None:
        """Validate the steps and build the pipeline.

        Args:
            steps: A list of (step_name, params) tuples, run in order.

        Raises:
            TypeError: If steps is not a list of (str, dict) tuples.
            UnknownStepError: If a step name is not registered.
            InvalidStepParamsError: If params don't match the step's signature.
        """
        if not isinstance(steps, list):
            raise TypeError(
                f"steps must be a list of (name, params) tuples, got {type(steps).__name__}"
            )
        for index, step in enumerate(steps):
            if not (
                isinstance(step, tuple)
                and len(step) == 2
                and isinstance(step[0], str)
                and isinstance(step[1], dict)
            ):
                raise TypeError(
                    f"step {index} must be a (name: str, params: dict) tuple, got {step!r}"
                )
            
        self._steps = deepcopy(steps)

        for step_name, params in self._steps:
            step_func = get_step(step_name)

            signature = inspect.signature(step_func)

            for param_name in params:
                if param_name not in signature.parameters:
                    raise InvalidStepParamsError(
                        f"{step_name}() got an unexpected parameter '{param_name}'"
                    )

                if param_name == "text":
                    raise InvalidStepParamsError(
                        "'text' is supplied automatically by Pipeline"
                    )

    @property
    def steps(self) -> list[tuple[str, dict]]:
        """Return a copy of the configured steps.

        Example:
            >>> Pipeline([("lowercase", {})]).steps
            [('lowercase', {})]
        """
        return list(self._steps) # creates a new list, so modifying it won't affect the original list.

    def transform(self, text: str, return_tokens: bool = False) -> str|list[str]:
        """Run every step on text, in order.

        Args:
            text: The input text.
            return_tokens: If True, split the final result into words.

        Returns:
            The processed string, or a list of words if return_tokens is True.

        Example:
            >>> Pipeline([("lowercase", {})]).transform("NLP Rocks", return_tokens=True)
            ['nlp', 'rocks']
        """        
        for step_name, params in self._steps:
            step_func = get_step(step_name)
            text = step_func(text, **params)

        if return_tokens:
            return text.split()
        return text

    def transform_batch(self, texts: list[str], return_tokens: bool = False) -> list[str|list[str]]:
        """Apply transform() to each text, keeping the input order.

        Example:
            >>> Pipeline([("lowercase", {})]).transform_batch(["A", "", "B"])
            ['a', '', 'b']
        """
        return [self.transform(text, return_tokens=return_tokens) for text in texts]

    def __repr__(self) -> str: 
        """Return a readable description of the pipeline."""
        return f"Pipeline(steps={self._steps})"

    