"""The official Python client for the Handball API (https://handballapi.com).

Handball results, fixtures, league tables, player and goalkeeper statistics, squads and team ratings, men and women.

>>> from handballapi import Client
>>> handball = Client("...")
>>> for match in handball.results.yesterday().items():
...     print(match["home"]["name"], match["home"]["goals"], match["away"]["goals"], match["away"]["name"])
"""

from ._client import BASE_URL, AsyncClient, Client
from ._errors import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    HandballAPIError,
    UpgradeRequiredError,
    ValidationError,
)
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = [
    "Client",
    "AsyncClient",
    "Response",
    "AsyncResponse",
    "RateLimit",
    "BASE_URL",
    "HandballAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "UpgradeRequiredError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "QuotaExceededError",
    "ServerError",
    "__version__",
]
