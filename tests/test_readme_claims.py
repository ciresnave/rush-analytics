"""README claims that no other test held: its lists, its floor, and the absence of pacing."""

import json
import re
import tomllib
from pathlib import Path

import httpx
import pytest

import rush_analytics
import rush_analytics.client as client_module
from rush_analytics import RushAnalyticsClient

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


def listed_after(label: str) -> set[str]:
    """The backticked words after ``label`` in the README's call table, on its own row."""
    (row,) = [line for line in README.splitlines() if line.startswith(f"| `{label}(")]
    notes = row.split("|")[2].split(":", 1)[1]
    notes = notes.replace("(needs `competitor`)", "")
    names = re.findall(r"`([^`]+)`", notes)
    assert len(names) == len(set(names)), f"{label}: a name is listed twice"
    return set(names)


def test_the_readme_lists_the_kinds_and_reports_the_client_accepts() -> None:
    assert listed_after("result") == set(client_module.RESULT_KINDS)
    assert listed_after("rank_tracker_result") == set(client_module.RANK_TRACKER_REPORTS)
    assert listed_after("ai_tracker_result") == set(client_module.AI_TRACKER_REPORTS)
    assert listed_after("gds") == set(client_module.GDS_REPORTS)


def test_the_methods_table_names_every_public_method() -> None:
    (table,) = re.findall(r"\| Methods \| Purpose \|\n\|---\|---\|\n((?:\|.*\n)+)", README)
    named = set(re.findall(r"`(\w+)`", table))
    public = {n for n in dir(RushAnalyticsClient) if not n.startswith("_")} - {"close"}

    assert named == public


def test_the_readme_python_floor_matches_requires_python() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    claimed = re.search(r"Python (\d+\.\d+) or later", README)

    assert claimed
    assert project["requires-python"] == f">={claimed[1]}"


def test_the_client_does_not_pace_successful_calls(monkeypatch) -> None:
    waited: list[float] = []
    monkeypatch.setattr(client_module.time, "sleep", waited.append)
    requests: list[httpx.Request] = []

    def reply(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={})

    client = RushAnalyticsClient("k", transport=httpx.MockTransport(reply))
    for _ in range(5):
        client.balance()

    assert len(requests) == 5
    assert waited == []


def test_a_key_passed_as_a_field_is_replaced_by_the_clients() -> None:
    seen: list[bytes] = []

    def reply(request: httpx.Request) -> httpx.Response:
        seen.append(request.content)
        return httpx.Response(200, json={})

    client = RushAnalyticsClient("real", transport=httpx.MockTransport(reply))
    client.create_top10(name="n", apikey="mine")

    assert json.loads(seen[0]) == {"name": "n", "apikey": "real"}


def test_the_constructor_defaults_and_checks_in_the_readme() -> None:
    import inspect

    from rush_analytics import AsyncRushAnalyticsClient

    for cls in (RushAnalyticsClient, AsyncRushAnalyticsClient):
        parameters = inspect.signature(cls).parameters
        assert [
            p for p in parameters if parameters[p].kind is not inspect.Parameter.KEYWORD_ONLY
        ] == ["api_key"]
        assert parameters["timeout"].default == 30.0
        assert parameters["retries"].default == 2
        assert list(parameters) == ["api_key", "base_url", "timeout", "retries", "transport"]
        with pytest.raises(ValueError):
            cls("")
        with pytest.raises(ValueError):
            cls("k", retries=-1)


def test_periods_are_sent_as_given_and_none_leaves_them_out() -> None:
    requests: list[httpx.Request] = []

    def reply(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json={})

    client = RushAnalyticsClient("k", transport=httpx.MockTransport(reply))
    client.rank_tracker_result("dynamic", 1, period_start="2026-01-01", period_end="soon")
    client.rank_tracker_result("dynamic", 1)

    assert dict(requests[0].url.params) == {
        "periodStart": "2026-01-01",
        "periodEnd": "soon",
        "apikey": "k",
    }
    assert dict(requests[1].url.params) == {"apikey": "k"}


def test_the_readme_names_the_distribution_the_project_declares() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

    assert f"`{project['name']}`" in README


@pytest.mark.parametrize("retries", [0, 1, 3])
def test_a_get_is_tried_retries_plus_one_times_with_doubling_waits(
    monkeypatch, retries
) -> None:
    waited: list[float] = []
    monkeypatch.setattr(client_module.time, "sleep", waited.append)
    count: list[int] = []

    def reply(request: httpx.Request) -> httpx.Response:
        count.append(1)
        return httpx.Response(500)

    client = RushAnalyticsClient("k", retries=retries, transport=httpx.MockTransport(reply))
    with pytest.raises(rush_analytics.ServerError):
        client.balance()

    assert len(count) == retries + 1
    assert waited == [float(2**n) for n in range(retries)]


def test_the_default_base_url_drops_a_trailing_slash_and_close_exists() -> None:
    assert client_module.DEFAULT_BASE_URL == "https://app.rush-analytics.com/apiv2"
    client = RushAnalyticsClient("k", base_url="https://example.test/api/")
    assert "https://example.test/api'" in repr(client)
    client.close()
    assert hasattr(rush_analytics.AsyncRushAnalyticsClient, "aclose")


def test_an_unlisted_status_raises_apierror_itself_with_a_scrubbed_body() -> None:
    def reply(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, text="  bad key secret-key  \n")

    client = RushAnalyticsClient("secret-key", transport=httpx.MockTransport(reply))
    with pytest.raises(rush_analytics.APIError) as caught:
        client.balance()

    assert type(caught.value) is rush_analytics.APIError
    assert caught.value.body == "bad key ***"


def test_a_retry_after_header_is_not_read(monkeypatch: pytest.MonkeyPatch) -> None:
    waits: list[float] = []
    monkeypatch.setattr(client_module.time, "sleep", waits.append)
    calls = []

    def reply(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        if len(calls) == 1:
            return httpx.Response(429, headers={"Retry-After": "99"})
        return httpx.Response(200, json={})

    client = RushAnalyticsClient("k", transport=httpx.MockTransport(reply))
    client.balance()

    assert waits == [1.0]


def test_a_redirect_is_not_followed_and_raises_apierror() -> None:
    def reply(request: httpx.Request) -> httpx.Response:
        return httpx.Response(302, headers={"Location": "http://example.test/"})

    client = RushAnalyticsClient("k", transport=httpx.MockTransport(reply))
    with pytest.raises(rush_analytics.APIError) as caught:
        client.balance()

    assert caught.value.status_code == 302


def test_the_async_client_raises_argument_errors_at_the_call() -> None:
    """The README says an argument error is raised by the call, before anything is awaited."""
    client = rush_analytics.AsyncRushAnalyticsClient("key")
    with pytest.raises(ValueError, match="unknown result kind"):
        client.result("nope", 1)
    with pytest.raises(ValueError):
        client.rank_tracker_result("competitors_positions", 1)
