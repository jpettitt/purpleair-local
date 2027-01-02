"""Async HTTP client for a PurpleAir sensor's local /json endpoint.

Delegates HTTP fetching, retry policy, timeout handling, encoding fallback
(``errors="replace"`` for Latin-1 SSIDs and ``text/html`` responses), and
JSON-object validation to ``purpleair_api.PurpleAirLocalAPI.AsyncPurpleAirLocalAPI``.

Re-exports the integration's error hierarchy and ``PurpleAirClient`` class so
callers (coordinator, config flow, tests) keep their existing imports and
exception taxonomy:

  - ``PurpleAirError`` (``PurpleAirDeviceError``): base error class.
  - ``PurpleAirConnectionError`` (``PurpleAirDeviceOfflineError``): network
    failure (DNS, refused, reset); retried once when averaged, never when live.
  - ``PurpleAirTimeoutError`` (``PurpleAirDeviceTimeoutError``): request
    exceeded timeout; retried once when averaged, never when live.
  - ``PurpleAirInvalidResponseError`` (``PurpleAirDeviceInvalidResponseError``):
    HTTP status >=400, non-JSON body, or non-object JSON; never retried.
"""

from __future__ import annotations

import aiohttp
from purpleair_api.PurpleAirAPIError import (
    PurpleAirDeviceError as PurpleAirError,
    PurpleAirDeviceInvalidResponseError as PurpleAirInvalidResponseError,
    PurpleAirDeviceOfflineError as PurpleAirConnectionError,
    PurpleAirDeviceTimeoutError as PurpleAirTimeoutError,
)
from purpleair_api.PurpleAirLocalAPI import AsyncPurpleAirLocalAPI

from .const import DEFAULT_REQUEST_TIMEOUT_S


class PurpleAirClient(AsyncPurpleAirLocalAPI):
    """Thin async client for a single sensor's local HTTP API.

    Wraps ``purpleair_api.PurpleAirLocalAPI.AsyncPurpleAirLocalAPI`` with the
    integration's default request timeout while reusing Home Assistant's shared
    ``aiohttp.ClientSession``.
    """

    def __init__(
        self,
        host: str,
        session: aiohttp.ClientSession,
        *,
        timeout: float = DEFAULT_REQUEST_TIMEOUT_S,
    ) -> None:
        super().__init__(host, session, timeout=timeout)


__all__ = [
    "PurpleAirClient",
    "PurpleAirConnectionError",
    "PurpleAirError",
    "PurpleAirInvalidResponseError",
    "PurpleAirTimeoutError",
]
