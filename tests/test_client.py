import asyncio
import json
import logging

import httpx
import pytest

import rush_analytics
import rush_analytics.client as client_module
from rush_analytics import (
    APIError,
    AsyncRushAnalyticsClient,
    BadRequestError,
    ForbiddenError,
    NotFoundError,
    RateLimitError,
    ResponseError,
    RushAnalyticsClient,
    ServerError,
    TransportError,
)

KEY = "secret-key-123"
API = "/apiv2"


class Recorder:
    """A fake server: replays the given replies and records the requests."""

    def __init__(self, *replies):
        self.replies = list(replies) or [httpx.Response(200, json={"ok": True})]
        self.requests = []

    def __call__(self, request):
        self.requests.append(request)
        reply = self.replies[min(len(self.requests), len(self.replies)) - 1]
        if isinstance(reply, type):
            raise reply(f"failed: {request.url}", request=request)
        return reply


def make(recorder, **kwargs):
    return RushAnalyticsClient(KEY, transport=httpx.MockTransport(recorder), **kwargs)


@pytest.fixture(autouse=True)
def sleeps(monkeypatch):
    waited = []

    async def fake_async_sleep(seconds):
        waited.append(seconds)

    monkeypatch.setattr(client_module.time, "sleep", waited.append)
    monkeypatch.setattr(client_module.asyncio, "sleep", fake_async_sleep)
    return waited


GET_CASES = [
    (lambda c: c.status(2, 7), "/status/2/7", {}),
    (lambda c: c.balance(), "/balance", {}),
    (lambda c: c.project_ids(), "/projectids", {}),
    (lambda c: c.project_ids(0), "/projectids", {"projecttype": "0"}),
    *[
        (lambda c, k=k: c.result(k, 5), f"/result/{k}/5", {})
        for k in sorted(client_module.RESULT_KINDS)
    ],
    *[
        (lambda c, r=r: c.gds(r, 5), f"/gds/{r}/5", {})
        for r in sorted(client_module.GDS_REPORTS)
    ],
    *[
        (lambda c, r=r: c.ai_tracker_result(r, 5), f"/result/ai-results-tracker/{r}/5", {})
        for r in sorted(client_module.AI_TRACKER_REPORTS)
    ],
    *[
        (
            lambda c, r=r: c.rank_tracker_result(r, 5, 2, competitor="x.com"),
            f"/result/ranktracker/{r}/5/2",
            {"competitor": "x.com"},
        )
        for r in sorted(client_module.RANK_TRACKER_REPORTS)
    ],
    (
        lambda c: c.rank_tracker_result(
            "dynamic", 5, period_start="2026-01-01", period_end="2026-02-01"
        ),
        "/result/ranktracker/dynamic/5/1",
        {"periodStart": "2026-01-01", "periodEnd": "2026-02-01"},
    ),
]


@pytest.mark.parametrize(("call", "path", "params"), GET_CASES)
def test_get_routes(call, path, params):
    server = Recorder()
    assert call(make(server)) == {"ok": True}
    (request,) = server.requests
    assert request.method == "GET"
    assert request.url.host == "app.rush-analytics.com"
    assert request.url.path == API + path
    assert dict(request.url.params) == {**params, "apikey": KEY}


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("create_rank_tracker", "/create/ranktracker"),
        ("create_fast_positions", "/create/fpp"),
        ("create_top10", "/create/top10"),
        ("create_indexation", "/create/indexation"),
        ("create_suggest", "/create/suggest"),
        ("create_wordstat", "/create/wordstat"),
        ("create_adwords", "/create/adwords"),
        ("create_ai_results_tracker", "/create/ai-results-tracker"),
    ],
)
def test_create_routes(method, path):
    server = Recorder(httpx.Response(201, json={"id": 1, "type": 2}))
    reply = getattr(make(server), method)(name="n", keywords=["k"])
    assert reply == {"id": 1, "type": 2}
    (request,) = server.requests
    assert request.method == "POST"
    assert request.url.path == API + path
    assert not request.url.query
    assert json.loads(request.content) == {"name": "n", "keywords": ["k"], "apikey": KEY}


def test_update_rank_tracker():
    server = Recorder()
    make(server).update_rank_tracker(9)
    assert server.requests[0].url.path == API + "/update/ranktracker"
    assert json.loads(server.requests[0].content) == {"projectId": 9, "apikey": KEY}


@pytest.mark.parametrize(
    ("method", "name"),
    [
        ("languages", "apiLanguages"),
        ("google_regions", "apiRegionsGoogle"),
        ("yandex_regions", "apiRegionsYandex"),
        ("frequencies", "apiFrequencies"),
    ],
)
def test_reference_lists_send_no_key(method, name):
    server = Recorder(httpx.Response(200, text="Daily - 0<br>Weekly - 1<br>"))
    assert getattr(make(server), method)() == ["Daily - 0", "Weekly - 1"]
    assert str(server.requests[0].url) == f"https://app.rush-analytics.com/{name}.php"


@pytest.mark.parametrize(
    "call",
    [
        lambda c: c.result("nope", 1),
        lambda c: c.gds("nope", 1),
        lambda c: c.ai_tracker_result("nope", 1),
        lambda c: c.rank_tracker_result("nope", 1),
        lambda c: c.rank_tracker_result("competitors_positions", 1),
        lambda c: c.result("fpp", "1/../2"),
    ],
)
def test_bad_arguments_send_nothing(call):
    server = Recorder()
    with pytest.raises(ValueError):
        call(make(server))
    assert server.requests == []


@pytest.mark.parametrize(
    ("status", "error"),
    [
        (400, BadRequestError),
        (403, ForbiddenError),
        (404, NotFoundError),
        (418, APIError),
        (429, RateLimitError),
        (500, ServerError),
        (503, ServerError),
    ],
)
def test_error_statuses_never_carry_the_key(status, error):
    server = Recorder(httpx.Response(status, text=f"Invalid API key {KEY}"))
    with pytest.raises(error) as caught:
        make(server, retries=0).balance()
    assert type(caught.value) is error
    assert caught.value.status_code == status
    assert KEY not in str(caught.value)
    assert KEY not in caught.value.body


def test_non_json_success():
    with pytest.raises(ResponseError):
        make(Recorder(httpx.Response(200, text="Unknown API function"))).balance()


def test_transport_error_hides_the_key():
    with pytest.raises(TransportError) as caught:
        make(Recorder(httpx.ConnectError), retries=0).balance()
    assert KEY not in str(caught.value)
    assert caught.value.__cause__ is None
    assert caught.value.__suppress_context__


@pytest.mark.parametrize(
    "first", [httpx.Response(429), httpx.Response(500), httpx.ReadTimeout]
)
def test_get_is_retried(first, sleeps):
    server = Recorder(first, httpx.Response(200, json=1))
    assert make(server).balance() == 1
    assert len(server.requests) == 2
    assert sleeps == [1.0]


def test_retries_are_bounded(sleeps):
    server = Recorder(httpx.Response(500))
    with pytest.raises(ServerError):
        make(server).balance()
    assert len(server.requests) == 3
    assert sleeps == [1.0, 2.0]


def test_client_errors_are_not_retried():
    server = Recorder(httpx.Response(400))
    with pytest.raises(BadRequestError):
        make(server).balance()
    assert len(server.requests) == 1


@pytest.mark.parametrize("first", [httpx.Response(500), httpx.ReadTimeout])
def test_post_is_never_retried(first):
    server = Recorder(first, httpx.Response(201, json={}))
    with pytest.raises((ServerError, TransportError)):
        make(server).create_top10(name="n")
    assert len(server.requests) == 1


@pytest.mark.parametrize("kwargs", [{"retries": -1}, {}])
def test_constructor_validation(kwargs):
    with pytest.raises(ValueError):
        RushAnalyticsClient(KEY if kwargs else "", **kwargs)


def test_repr_hides_the_key():
    assert KEY not in repr(make(Recorder()))


def test_context_manager_closes():
    with make(Recorder()) as client:
        pass
    with pytest.raises(RuntimeError):
        client.balance()


def test_async_client(sleeps):
    server = Recorder(
        httpx.Response(503),
        httpx.Response(200, json={"status": "done"}),
        httpx.Response(403, text="no"),
        httpx.ConnectError,
    )

    async def run():
        transport = httpx.MockTransport(server)
        async with AsyncRushAnalyticsClient(KEY, transport=transport, retries=1) as client:
            assert await client.status(1, 2) == {"status": "done"}
            with pytest.raises(ForbiddenError):
                await client.create_top10(name="n")
            with pytest.raises(TransportError):
                await client.balance()

    asyncio.run(run())
    assert len(server.requests) == 5
    assert sleeps == [1.0, 1.0]


def test_every_exported_error_derives_from_the_base():
    names = [n for n in rush_analytics.__all__ if n.endswith("Error")]
    errors = [getattr(rush_analytics, n) for n in names]
    assert len(errors) == 9
    assert all(issubclass(e, rush_analytics.RushAnalyticsError) for e in errors)


def test_async_client_has_the_same_endpoint_methods():
    def public(cls):
        lifecycle = {"close", "aclose"}
        return {n for n in dir(cls) if not n.startswith("_") and n not in lifecycle}

    assert public(AsyncRushAnalyticsClient) == public(RushAnalyticsClient)


def test_httpx_logs_the_key_at_info(caplog):
    with caplog.at_level(logging.INFO, logger="httpx"):
        make(Recorder()).balance()
    assert KEY in caplog.text


def test_a_failure_reported_with_status_200_is_returned_as_is():
    body = {"success": False, "errors": "no"}
    assert make(Recorder(httpx.Response(200, json=body))).balance() == body
