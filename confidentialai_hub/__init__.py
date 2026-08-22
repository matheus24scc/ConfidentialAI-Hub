"""confidentialai_hub - redator de PII."""

__version__ = "0.1.0"

from .redactor import Redactor  # noqa: F401

__all__ = ["Redactor", "__version__"]
