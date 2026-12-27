"""Exceptions raised by the client. None of them carries the API key."""


class RushAnalyticsError(Exception):
    """Base class for every error raised by this package."""


class TransportError(RushAnalyticsError):
    """The request did not get an HTTP response (timeout, DNS, TLS, ...)."""


class ResponseError(RushAnalyticsError):
    """A successful response had a body that could not be decoded."""


class APIError(RushAnalyticsError):
    """The API answered with a status other than 2xx (redirects are not followed)."""

    def __init__(self, status_code: int, body: str) -> None:
        """Keep both as attributes.

        The message is "HTTP <status>: <body>", or "HTTP <status>" for an empty body.
        """
        super().__init__(f"HTTP {status_code}: {body}" if body else f"HTTP {status_code}")
        self.status_code = status_code
        self.body = body


class BadRequestError(APIError):
    """400: invalid input."""


class ForbiddenError(APIError):
    """403: plan without API access, expired subscription or no free threads (the vendor's list)."""


class NotFoundError(APIError):
    """404: no such resource."""


class RateLimitError(APIError):
    """429: too many requests."""


class ServerError(APIError):
    """5xx: the server failed."""
