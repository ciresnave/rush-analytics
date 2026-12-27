"""One test per docstring claim that no other test held (see the docstring census)."""

import asyncio
import inspect
import json

import httpx
import pytest

import rush_analytics.client as client_module
from rush_analytics import (
    APIError,
    AsyncRushAnalyticsClient,
    ResponseError,
    RushAnalyticsClient,
)

KEY = "doc-key-789"


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    async def async_sleep(seconds):
        pass

    monkeypatch.setattr(client_module.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(client_module.asyncio, "sleep", async_sleep)


def serve(reply):
    seen = []

    def handler(request):
        seen.append(request)
        return reply

    return seen, httpx.MockTransport(handler)


def sync_client(reply=None, **kwargs):
    seen, transport = serve(reply or httpx.Response(200, json={}))
    return RushAnalyticsClient(KEY, transport=transport, **kwargs), seen


def endpoint_names(cls):
    skip = {"close", "aclose"}
    return {n for n in dir(cls) if not n.startswith("_") and n not in skip}


def test_every_endpoint_is_defined_once_on_the_shared_base():
    for cls in (RushAnalyticsClient, AsyncRushAnalyticsClient):
        own = {n for n in vars(cls) if not n.startswith("_")}
        assert own <= {"close", "aclose"}
    assert endpoint_names(RushAnalyticsClient)


CALLS = [
    ("create_rank_tracker", {"name": "n"}, "POST", "/create/ranktracker"),
    ("create_fast_positions", {"name": "n"}, "POST", "/create/fpp"),
    ("create_top10", {"name": "n"}, "POST", "/create/top10"),
    ("create_indexation", {"name": "n"}, "POST", "/create/indexation"),
    ("create_suggest", {"name": "n"}, "POST", "/create/suggest"),
    ("create_wordstat", {"name": "n"}, "POST", "/create/wordstat"),
    ("create_adwords", {"name": "n"}, "POST", "/create/adwords"),
    ("create_ai_results_tracker", {"name": "n"}, "POST", "/create/ai-results-tracker"),
    ("balance", {}, "GET", "/balance"),
    ("project_ids", {}, "GET", "/projectids"),
]


@pytest.mark.parametrize(("name", "fields", "method", "path"), CALLS)
def test_the_method_and_path_in_the_docstring_are_the_request_made(name, fields, method, path):
    assert f"{method} {path}" in getattr(RushAnalyticsClient, name).__doc__
    client, seen = sync_client()
    getattr(client, name)(**fields)
    assert seen[0].method == method
    assert seen[0].url.path == "/apiv2" + path


def test_create_sends_the_fields_as_the_body_and_returns_the_reply():
    client, seen = sync_client(httpx.Response(201, json={"id": 4, "type": 1}))
    assert client.create_top10(name="n", keywords=["a"]) == {"id": 4, "type": 1}
    assert json.loads(seen[0].content) == {"name": "n", "keywords": ["a"], "apikey": KEY}


def test_update_rank_tracker_posts_the_project_id():
    assert "POST /update/ranktracker" in RushAnalyticsClient.update_rank_tracker.__doc__
    client, seen = sync_client()
    client.update_rank_tracker(11)
    assert (seen[0].method, seen[0].url.path) == ("POST", "/apiv2/update/ranktracker")
    assert json.loads(seen[0].content)["projectId"] == 11


def test_status_path_is_type_then_project():
    assert "GET /status/<project_type>/<project_id>" in RushAnalyticsClient.status.__doc__
    client, seen = sync_client()
    client.status(3, 8)
    assert seen[0].url.path == "/apiv2/status/3/8"


def test_project_ids_sends_projecttype_only_when_given():
    client, seen = sync_client()
    client.project_ids()
    client.project_ids(5)
    assert "projecttype" not in seen[0].url.params
    assert seen[1].url.params["projecttype"] == "5"


def test_result_path_is_kind_then_project():
    assert "GET /result/<kind>/<project_id>" in RushAnalyticsClient.result.__doc__
    client, seen = sync_client()
    client.result("top10", 6)
    assert seen[0].url.path == "/apiv2/result/top10/6"


def test_an_unknown_kind_or_report_raises_value_error_and_sends_nothing():
    client, seen = sync_client()
    for call in (
        lambda: client.result("nope", 1),
        lambda: client.ai_tracker_result("nope", 1),
        lambda: client.gds("nope", 1),
        lambda: client.rank_tracker_result("competitors_positions", 1),
    ):
        with pytest.raises(ValueError):
            call()
    assert seen == []


def test_rank_tracker_page_defaults_to_one_and_competitor_is_left_out_when_none():
    client, seen = sync_client()
    client.rank_tracker_result("dynamic", 2)
    assert seen[0].url.path == "/apiv2/result/ranktracker/dynamic/2/1"
    assert dict(seen[0].url.params) == {"apikey": KEY}


def test_ai_tracker_periods_are_left_out_when_none_and_sent_when_given():
    client, seen = sync_client()
    client.ai_tracker_result("brand", 2)
    client.ai_tracker_result("brand", 2, period_start="a", period_end="b")
    assert dict(seen[0].url.params) == {"apikey": KEY}
    assert dict(seen[1].url.params) == {"apikey": KEY, "periodStart": "a", "periodEnd": "b"}


@pytest.mark.parametrize(
    ("method", "name"),
    [
        ("languages", "apiLanguages"),
        ("google_regions", "apiRegionsGoogle"),
        ("yandex_regions", "apiRegionsYandex"),
        ("frequencies", "apiFrequencies"),
    ],
)
def test_reference_lists_come_from_the_host_root_as_non_empty_stripped_lines(method, name):
    assert f"/{name}.php" in getattr(RushAnalyticsClient, method).__doc__
    reply = httpx.Response(200, text=" a - 1 <br><br>  <br>b - 2<br>")
    seen, transport = serve(reply)
    client = RushAnalyticsClient(
        KEY, base_url="https://example.test/deep/api", transport=transport
    )
    assert getattr(client, method)() == ["a - 1", "b - 2"]
    assert str(seen[0].url) == f"https://example.test/{name}.php"
    assert KEY not in str(seen[0].url) and not seen[0].url.params


@pytest.mark.parametrize("cls", [RushAnalyticsClient, AsyncRushAnalyticsClient])
def test_repr_is_the_class_name_and_base_url(cls):
    assert repr(cls(KEY, base_url="https://example.test/x/")) == (
        f"{cls.__name__}(base_url='https://example.test/x')"
    )


@pytest.mark.parametrize("cls", [RushAnalyticsClient, AsyncRushAnalyticsClient])
def test_constructor_rejects_empty_key_and_negative_retries_but_allows_zero(cls):
    with pytest.raises(ValueError):
        cls("")
    with pytest.raises(ValueError):
        cls(KEY, retries=-1)
    assert cls(KEY, retries=0)


def test_timeout_is_in_seconds_and_passed_to_httpx():
    assert RushAnalyticsClient(KEY, timeout=4.5)._http.timeout == httpx.Timeout(4.5)
    assert AsyncRushAnalyticsClient(KEY, timeout=4.5)._http.timeout == httpx.Timeout(4.5)


def test_retries_zero_makes_one_attempt_and_the_transport_is_the_given_one():
    seen, transport = serve(httpx.Response(500))
    with pytest.raises(APIError):
        RushAnalyticsClient(KEY, retries=0, transport=transport).balance()
    assert len(seen) == 1


def test_close_closes_the_underlying_client():
    client, _ = sync_client()
    assert not client._http.is_closed
    client.close()
    assert client._http.is_closed
    with pytest.raises(RuntimeError):
        client.balance()


def test_enter_returns_the_client_and_exit_closes_it():
    client, _ = sync_client()
    with client as entered:
        assert entered is client
        assert not client._http.is_closed
    assert client._http.is_closed


def test_async_aclose_and_context_manager_close_the_underlying_client():
    async def run():
        _, transport = serve(httpx.Response(200, json={}))
        client = AsyncRushAnalyticsClient(KEY, transport=transport)
        async with client as entered:
            assert entered is client
            assert not client._http.is_closed
        assert client._http.is_closed
        other = AsyncRushAnalyticsClient(KEY, transport=transport)
        await other.aclose()
        assert other._http.is_closed
        with pytest.raises(RuntimeError):
            await other.balance()

    asyncio.run(run())


def test_every_async_endpoint_method_returns_an_awaitable():
    calls = {
        "create_top10": lambda c: c.create_top10(name="n"),
        "update_rank_tracker": lambda c: c.update_rank_tracker(1),
        "status": lambda c: c.status(1, 2),
        "balance": lambda c: c.balance(),
        "project_ids": lambda c: c.project_ids(),
        "result": lambda c: c.result("fpp", 1),
        "rank_tracker_result": lambda c: c.rank_tracker_result("dynamic", 1),
        "ai_tracker_result": lambda c: c.ai_tracker_result("brand", 1),
        "gds": lambda c: c.gds("schema", 1),
        "languages": lambda c: c.languages(),
        "google_regions": lambda c: c.google_regions(),
        "yandex_regions": lambda c: c.yandex_regions(),
        "frequencies": lambda c: c.frequencies(),
    }
    missing = (
        endpoint_names(AsyncRushAnalyticsClient)
        - set(calls)
        - {n for n in endpoint_names(AsyncRushAnalyticsClient) if n.startswith("create_")}
    )
    assert missing == set()

    async def run():
        _, transport = serve(httpx.Response(200, json={"ok": 1}, headers={}))
        async with AsyncRushAnalyticsClient(KEY, transport=transport) as client:
            for name, call in calls.items():
                pending = call(client)
                assert inspect.isawaitable(pending), name
                await pending
            for name in endpoint_names(AsyncRushAnalyticsClient):
                if name.startswith("create_"):
                    pending = getattr(client, name)(name="n")
                    assert inspect.isawaitable(pending), name
                    await pending

    asyncio.run(run())


def test_an_unreadable_body_error_does_not_carry_the_key():
    client, _ = sync_client(httpx.Response(200, text=f"oops {KEY}"))
    with pytest.raises(ResponseError) as caught:
        client.balance()
    assert KEY not in str(caught.value)
    assert "***" in str(caught.value)


def test_api_error_keeps_status_and_body_and_formats_the_message():
    with_body = APIError(404, "gone")
    assert (with_body.status_code, with_body.body, str(with_body)) == (
        404,
        "gone",
        "HTTP 404: gone",
    )
    empty = APIError(500, "")
    assert (empty.status_code, empty.body, str(empty)) == (500, "", "HTTP 500")


@pytest.mark.parametrize("status", [301, 302, 304])
def test_a_redirect_status_raises_api_error_though_it_is_not_an_error_status(status):
    client, _ = sync_client(httpx.Response(status))
    with pytest.raises(APIError) as caught:
        client.balance()
    assert type(caught.value) is APIError
    assert caught.value.status_code == status


def test_forbidden_error_lists_only_the_vendor_documented_403_causes() -> None:
    """The vendor's swagger.json (read 2026-12-27) gives for 403: not available on your
    plan, subscription expired, no more free API threads. A bad key is not listed."""
    from pathlib import Path

    from rush_analytics.errors import ForbiddenError

    readme = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
    for text in (ForbiddenError.__doc__ or "", readme):
        assert "bad key" not in text.split("ForbiddenError")[-1][:200]
    assert "plan without API access" in (ForbiddenError.__doc__ or "")
