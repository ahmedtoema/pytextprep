"""Exception hierarchy for pytextprep; all errors subclass PyTextPrepError."""
class PyTextPrepError(Exception):
    """Base exception for pytextprep; catch this to handle any library error.

    Example:
        >>> from pytextprep import Pipeline
        >>> try:
        ...     Pipeline([("remove_url", {})])
        ... except PyTextPrepError as error:
        ...     print(error)
        'remove_url' is not a step. Did you mean 'remove_urls'?
    """

class UnknownStepError(PyTextPrepError):
    """Raised when a pipeline step is not registered."""


class InvalidStepParamsError(PyTextPrepError):
    """Raised when a step receives invalid parameters."""