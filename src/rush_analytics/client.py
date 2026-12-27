"""Synchronous and asynchronous clients.

The routes follow the vendor's OpenAPI document:
https://app.rush-analytics.com/apiv2/doc/swagger.json

Every endpoint is defined once, on ``_Endpoints``. On ``RushAnalyticsClient``
the methods return the decoded response; on ``AsyncRushAnalyticsClient`` they
return an awaitable of it.

Request fields for the ``create_*`` methods are passed as keyword arguments
using the API's own names (for example ``dataCollectionFrequency``).
"""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass
from typing import Any, Self

import httpx

from .errors import (
    APIError,
    BadRequestError,
    ForbiddenError,
    NotFoundError,
    RateLimitError,
    ResponseError,
    ServerError,
    TransportError,
)

DEFAULT_BASE_URL = "https://app.rush-analytics.com/apiv2"
DEFAULT_TIMEOUT = 30.0
DEFAULT_RETRIES = 2

RANK_TRACKER_REPORTS = frozenset(
    {
        "dynamic",
        "visibility",
        "competitors",
        "regions",
        "positions_history",
        "urls_history",
        "snippets_history",
        "competitors_visibility",
        "competitors_leaders",
        "competitors_positions",
        "compare_regions",
    }
)
RESULT_KINDS = frozenset({"fpp", "top10", "indexation", "suggest", "wordstat", "adwords"})
AI_TRACKER_REPORTS = frozenset(
    {"brand", "sources", "competitors/brands", "competitors/domains"}
)
GDS_REPORTS = frozenset(
    {"schema", "positions", "tops", "competitors_visibility", "visibility"}
)

_STATUS_ERRORS: dict[int, type[APIError]] = {
    400: BadRequestError,
    403: ForbiddenError,
    404: NotFoundError,
    429: RateLimitError,
}


@dataclass(frozen=True)
class _Request:
    method: str
    url: str
    params: dict[str, Any] | None = None
    json: dict[str, Any] | None = None
    lines: bool = False


def _check(value: str, allowed: frozenset[str], what: str) -> str:
    if value not in allowed:
        raise ValueError(f"unknown {what} {value!r}; expected one of {sorted(allowed)}")
    return value


class _Endpoints:
    def __init__(self, api_key: str, base_url: str, retries: int) -> None:
        """Store the settings; ValueError for an empty ``api_key`` or negative ``retries``.

        A trailing "/" is removed from ``base_url``.
        """
        if not api_key:
            raise ValueError("api_key must not be empty")
        if retries < 0:
            raise ValueError("retries must be zero or more")
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._retries = retries

    def __repr__(self) -> str:
        """The class name and ``base_url``; the key is not shown."""
        return f"{type(self).__name__}(base_url={self._base_url!r})"

    def _call(self, request: _Request) -> Any:
        raise NotImplementedError

    def _get(self, path: str, **params: Any) -> Any:
        query = {k: v for k, v in params.items() if v is not None}
        query["apikey"] = self._api_key
        return self._call(_Request("GET", self._base_url + path, params=query))

    def _post(self, path: str, fields: dict[str, Any]) -> Any:
        body = {**fields, "apikey": self._api_key}
        return self._call(_Request("POST", self._base_url + path, json=body))

    def _list(self, name: str) -> Any:
        url = str(httpx.URL(self._base_url).join(f"/{name}.php"))
        return self._call(_Request("GET", url, lines=True))

    # Project creation. Each returns {"id": ..., "type": ...}.

    def create_rank_tracker(self, **fields: Any) -> Any:
        """POST /create/ranktracker with ``fields`` as the body; returns the reply."""
        return self._post("/create/ranktracker", fields)

    def create_fast_positions(self, **fields: Any) -> Any:
        """POST /create/fpp with ``fields`` as the body; returns the reply."""
        return self._post("/create/fpp", fields)

    def create_top10(self, **fields: Any) -> Any:
        """POST /create/top10 with ``fields`` as the body; returns the reply."""
        return self._post("/create/top10", fields)

    def create_indexation(self, **fields: Any) -> Any:
        """POST /create/indexation with ``fields`` as the body; returns the reply."""
        return self._post("/create/indexation", fields)

    def create_suggest(self, **fields: Any) -> Any:
        """POST /create/suggest with ``fields`` as the body; returns the reply."""
        return self._post("/create/suggest", fields)

    def create_wordstat(self, **fields: Any) -> Any:
        """POST /create/wordstat with ``fields`` as the body; returns the reply."""
        return self._post("/create/wordstat", fields)

    def create_adwords(self, **fields: Any) -> Any:
        """POST /create/adwords with ``fields`` as the body; returns the reply."""
        return self._post("/create/adwords", fields)

    def create_ai_results_tracker(self, **fields: Any) -> Any:
        """POST /create/ai-results-tracker with ``fields`` as the body; returns the reply."""
        return self._post("/create/ai-results-tracker", fields)

    def update_rank_tracker(self, project_id: int) -> Any:
        """POST /update/ranktracker for ``project_id``; returns the decoded reply."""
        return self._post("/update/ranktracker", {"projectId": project_id})

    # Status and account.

    def status(self, project_type: int, project_id: int) -> Any:
        """GET /status/<project_type>/<project_id>; returns the decoded reply."""
        return self._get(f"/status/{int(project_type)}/{int(project_id)}")

    def balance(self) -> Any:
        """GET /balance; returns the decoded reply."""
        return self._get("/balance")

    def project_ids(self, project_type: int | None = None) -> Any:
        """GET /projectids; ``project_type`` is sent as ``projecttype`` unless None."""
        return self._get("/projectids", projecttype=project_type)

    # Results.

    def result(self, kind: str, project_id: int) -> Any:
        """GET /result/<kind>/<project_id> of a one-off project.

        ``kind`` must be in ``RESULT_KINDS``, else ValueError (nothing is sent).
        """
        _check(kind, RESULT_KINDS, "result kind")
        return self._get(f"/result/{kind}/{int(project_id)}")

    def rank_tracker_result(
        self,
        report: str,
        project_id: int,
        page: int = 1,
        *,
        period_start: str | None = None,
        period_end: str | None = None,
        competitor: str | None = None,
    ) -> Any:
        """One page (default 1) of a rank tracker report (see ``RANK_TRACKER_REPORTS``).

        The periods and ``competitor`` are keyword-only and left out when None.
        ValueError (nothing sent) for an unknown report, or for
        ``competitors_positions`` without a ``competitor``.
        """
        _check(report, RANK_TRACKER_REPORTS, "rank tracker report")
        if report == "competitors_positions" and not competitor:
            raise ValueError("competitors_positions requires a competitor")
        return self._get(
            f"/result/ranktracker/{report}/{int(project_id)}/{int(page)}",
            periodStart=period_start,
            periodEnd=period_end,
            competitor=competitor,
        )

    def ai_tracker_result(
        self,
        report: str,
        project_id: int,
        *,
        period_start: str | None = None,
        period_end: str | None = None,
    ) -> Any:
        """An AI results tracker report (see ``AI_TRACKER_REPORTS``).

        The periods are keyword-only and left out when None. ValueError (nothing
        sent) for an unknown report.
        """
        _check(report, AI_TRACKER_REPORTS, "AI tracker report")
        return self._get(
            f"/result/ai-results-tracker/{report}/{int(project_id)}",
            periodStart=period_start,
            periodEnd=period_end,
        )

    def gds(self, report: str, project_id: int) -> Any:
        """A Google Data Studio feed (see ``GDS_REPORTS``); ValueError if unknown."""
        _check(report, GDS_REPORTS, "GDS report")
        return self._get(f"/gds/{report}/{int(project_id)}")

    # Public reference lists. Each returns a list of text lines.

    def languages(self) -> Any:
        """GET /apiLanguages.php (host root, no key); returns the non-empty lines."""
        return self._list("apiLanguages")

    def google_regions(self) -> Any:
        """GET /apiRegionsGoogle.php (host root, no key); returns the non-empty lines."""
        return self._list("apiRegionsGoogle")

    def yandex_regions(self) -> Any:
        """GET /apiRegionsYandex.php (host root, no key); returns the non-empty lines."""
        return self._list("apiRegionsYandex")

    def frequencies(self) -> Any:
        """GET /apiFrequencies.php (host root, no key); returns the non-empty lines."""
        return self._list("apiFrequencies")

    # Shared request handling.

    def _delay(self, request: _Request, attempt: int, status: int | None) -> float | None:
        """Seconds to wait before retrying, or None to give up.

        Only GET is retried: repeating a POST could create (and bill) a second
        project. The API allows one call per second.
        """
        retryable = status is None or status == 429 or status >= 500
        if request.method != "GET" or not retryable or attempt >= self._retries:
            return None
        return float(2**attempt)

    def _scrub(self, text: str) -> str:
        return text.replace(self._api_key, "***")

    def _decode(self, request: _Request, response: httpx.Response) -> Any:
        status = response.status_code
        if not response.is_success:
            error = _STATUS_ERRORS.get(status, ServerError if status >= 500 else APIError)
            raise error(status, self._scrub(response.text.strip())[:500])
        if request.lines:
            return [line.strip() for line in response.text.split("<br>") if line.strip()]
        try:
            return response.json()
        except ValueError:
            body = self._scrub(response.text.strip())[:500]
            raise ResponseError(f"response was not JSON: {body}") from None

    def _transport_error(self, exc: httpx.RequestError) -> TransportError:
        return TransportError(self._scrub(f"{type(exc).__name__}: {exc}"))


class RushAnalyticsClient(_Endpoints):
    """Blocking client. Use as a context manager or call ``close()``."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        retries: int = DEFAULT_RETRIES,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        """Settings are keyword-only.

        ``timeout`` is in seconds. ``retries`` is how many times a failed GET is
        repeated (waits 1, 2, 4... seconds); a POST is never repeated.
        ``transport`` replaces the default httpx transport.
        """
        super().__init__(api_key, base_url, retries)
        self._http = httpx.Client(timeout=timeout, transport=transport)

    def _call(self, request: _Request) -> Any:
        attempt = 0
        while True:
            try:
                response = self._http.request(
                    request.method, request.url, params=request.params, json=request.json
                )
            except httpx.RequestError as exc:
                delay = self._delay(request, attempt, None)
                if delay is None:
                    # "from None": the httpx exception holds the URL with the key.
                    raise self._transport_error(exc) from None
            else:
                delay = self._delay(request, attempt, response.status_code)
                if delay is None:
                    return self._decode(request, response)
            time.sleep(delay)
            attempt += 1

    def close(self) -> None:
        """Close the underlying httpx client; further calls raise RuntimeError."""
        self._http.close()

    def __enter__(self) -> Self:
        """Return the client itself."""
        return self

    def __exit__(self, *exc_info: object) -> None:
        """Call ``close()``."""
        self.close()


class AsyncRushAnalyticsClient(_Endpoints):
    """Asyncio client: await every endpoint method."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float = DEFAULT_TIMEOUT,
        retries: int = DEFAULT_RETRIES,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        """Settings are keyword-only.

        ``timeout`` is in seconds. ``retries`` is how many times a failed GET is
        repeated (waits 1, 2, 4... seconds); a POST is never repeated.
        ``transport`` replaces the default httpx transport.
        """
        super().__init__(api_key, base_url, retries)
        self._http = httpx.AsyncClient(timeout=timeout, transport=transport)

    async def _call(self, request: _Request) -> Any:
        attempt = 0
        while True:
            try:
                response = await self._http.request(
                    request.method, request.url, params=request.params, json=request.json
                )
            except httpx.RequestError as exc:
                delay = self._delay(request, attempt, None)
                if delay is None:
                    raise self._transport_error(exc) from None
            else:
                delay = self._delay(request, attempt, response.status_code)
                if delay is None:
                    return self._decode(request, response)
            await asyncio.sleep(delay)
            attempt += 1

    async def aclose(self) -> None:
        """Close the underlying httpx client; further calls raise RuntimeError."""
        await self._http.aclose()

    async def __aenter__(self) -> Self:
        """Return the client itself."""
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        """Await ``aclose()``."""
        await self.aclose()
