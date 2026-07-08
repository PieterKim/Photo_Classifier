class PhotoClassifierError(Exception):
    """Base error for expected photo classifier failures."""


class InputValidationError(PhotoClassifierError):
    """Raised when CLI inputs are not usable."""


class NoImageFilesError(PhotoClassifierError):
    """Raised when the input folder does not contain supported images."""


class ConfigurationError(PhotoClassifierError):
    """Raised when required runtime settings are missing."""


class LlmAnalysisError(PhotoClassifierError):
    """Raised when image analysis through the LLM API fails."""
