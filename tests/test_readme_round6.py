"""README sentences added in round 6, each pinned to the behaviour it states."""

import asyncio

import httpx
import pytest

from rush_analytics import (
    APIError,
    AsyncRushAnalyticsClient,
    BadRequestError,
    ForbiddenError,
    NotFoundError,
    RateLimitError,
    ResponseError,
    RushAnalyticsClient,
    RushAnalyticsError,
    ServerError,
    TransportError,
)

KEY = "secret-key"


def _recorder(seen: list[httpx.Request], body: str = "{}") -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, text=body)

    return httpx.MockTransport(handler)


def test_status_is_a_plain_get_for_any_type_and_id() -> None:
    seen: list[httpx.Request] = []
    with RushAnalyticsClient(KEY, transport=_recorder(seen)) as client:
        client.status(7, 4242)
    (request,) = seen
    assert request.method == "GET"
    assert request.url.path == "/apiv2/status/7/4242"


def test_transport_takes_a_mock_transport_for_sync_and_async() -> None:
    seen: list[httpx.Request] = []
    with RushAnalyticsClient(KEY, transport=_recorder(seen)) as client:
        client.balance()

    async def run() -> None:
        async with AsyncRushAnalyticsClient(KEY, transport=_recorder(seen)) as aclient:
            await aclient.balance()

    asyncio.run(run())
    assert [r.url.path for r in seen] == ["/apiv2/balance", "/apiv2/balance"]


def test_project_ids_sends_projecttype_only_when_given() -> None:
    seen: list[httpx.Request] = []
    with RushAnalyticsClient(KEY, transport=_recorder(seen)) as client:
        client.project_ids()
        client.project_ids(5)
    assert "projecttype" not in seen[0].url.params
    assert seen[1].url.params["projecttype"] == "5"


def test_competitor_is_a_query_parameter_and_empty_counts_as_missing() -> None:
    seen: list[httpx.Request] = []
    with RushAnalyticsClient(KEY, transport=_recorder(seen)) as client:
        client.rank_tracker_result("competitors_positions", 1, competitor="rival.example")
        with pytest.raises(ValueError):
            client.rank_tracker_result("competitors_positions", 1, competitor="")
    assert len(seen) == 1
    assert seen[0].url.params["competitor"] == "rival.example"


def test_ai_tracker_report_with_a_slash_goes_into_the_path_as_written() -> None:
    seen: list[httpx.Request] = []
    with RushAnalyticsClient(KEY, transport=_recorder(seen)) as client:
        client.ai_tracker_result("competitors/brands", 9)
    assert seen[0].url.path == "/apiv2/result/ai-results-tracker/competitors/brands/9"


def test_reference_lists_come_from_the_host_root_without_a_key_and_split_on_br() -> None:
    seen: list[httpx.Request] = []
    transport = _recorder(seen, "a<br>\n b<br><br>c")
    with RushAnalyticsClient(KEY, base_url="https://x.test/apiv2/", transport=transport) as c:
        lines = c.languages()
    assert lines == ["a", "b", "c"]
    assert str(seen[0].url) == "https://x.test/apiLanguages.php"
    assert "apikey" not in seen[0].url.params


def test_error_classes_sit_where_the_readme_says() -> None:
    for direct in (TransportError, ResponseError, APIError):
        assert direct.__bases__ == (RushAnalyticsError,)
    for status_error in (
        BadRequestError,
        ForbiddenError,
        NotFoundError,
        RateLimitError,
        ServerError,
    ):
        assert status_error.__bases__ == (APIError,)


def test_argument_and_closed_client_errors_are_outside_the_package_hierarchy() -> None:
    with RushAnalyticsClient(KEY, transport=_recorder([])) as client:
        with pytest.raises(TypeError) as type_error:
            client.status(None, 1)  # type: ignore[arg-type]
        with pytest.raises(ValueError) as value_error:
            client.result("top10", "abc")  # type: ignore[arg-type]
    with pytest.raises(RuntimeError) as closed:
        client.balance()
    for caught in (type_error, value_error, closed):
        assert not isinstance(caught.value, RushAnalyticsError)


def test_key_is_in_the_query_for_get_and_in_the_json_body_for_post() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={})

    client = RushAnalyticsClient("k3y", transport=httpx.MockTransport(handler))
    client.balance()
    client.update_rank_tracker(1)
    get, post = seen
    assert get.url.params["apikey"] == "k3y"
    assert "apikey" not in post.url.params
    assert b'"apikey"' in post.content and b"k3y" in post.content


def test_timeout_seconds_apply_to_each_httpx_phase_separately() -> None:
    client = RushAnalyticsClient(KEY, timeout=7.5, transport=_recorder([]))
    timeout = client._http.timeout
    assert (timeout.connect, timeout.read, timeout.write, timeout.pool) == (7.5, 7.5, 7.5, 7.5)
