class NotFoundError(Exception):
    """Raised when a requested entity does not exist."""


class ValidationError(Exception):
    """Raised on a business-rule validation failure (maps to HTTP 400)."""
