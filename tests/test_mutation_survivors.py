"""Behaviour that mutation testing showed no test was holding."""

import asyncio

import httpx
import pytest

import rush_analytics.client as client_module
from rush_analytics import (
    APIError,
    AsyncRushAnalyticsClient,
    ResponseError,
    RushAnalyticsClient,
)


def replying(status, text=""):
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(status, text=text)

    return requests, httpx.MockTransport(handler)


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    async def async_sleep(seconds):
        pass

    monkeypatch.setattr(client_module.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(client_module.asyncio, "sleep", async_sleep)


@pytest.mark.parametrize("status", [431, 499])
def test_other_client_errors_are_not_retried(status):
    requests, transport = replying(status)

    with pytest.raises(APIError) as caught:
        RushAnalyticsClient("k", transport=transport).balance()

    assert len(requests) == 1
    assert type(caught.value) is APIError


def test_error_body_is_cut_at_500_characters():
    _, transport = replying(400, "x" * 600)

    with pytest.raises(APIError) as caught:
        RushAnalyticsClient("k", transport=transport).balance()

    assert "x" * 500 in str(caught.value)
    assert "x" * 501 not in str(caught.value)


def test_async_client_makes_every_retry():
    requests, transport = replying(500)
    client = AsyncRushAnalyticsClient("k", retries=2, transport=transport)

    with pytest.raises(APIError):
        asyncio.run(client.balance())

    assert len(requests) == 3


def test_default_timeout_is_30_seconds():
    assert client_module.DEFAULT_TIMEOUT == 30.0
    assert RushAnalyticsClient("k")._http.timeout == httpx.Timeout(30.0)


def test_report_periods_are_keyword_only():
    client = RushAnalyticsClient("k")

    with pytest.raises(TypeError):
        client.ai_tracker_result("x", 1, "2026-01-01")


def test_only_the_competitors_positions_report_needs_a_competitor():
    _, transport = replying(200, "{}")

    client = RushAnalyticsClient("k", transport=transport)

    assert client.rank_tracker_result("competitors", 1) == {}


def test_unreadable_body_is_cut_at_500_characters():
    _, transport = replying(200, "x" * 600)

    with pytest.raises(ResponseError) as caught:
        RushAnalyticsClient("k", transport=transport).balance()

    assert str(caught.value).endswith(": " + "x" * 500)


def test_client_settings_are_keyword_only():
    with pytest.raises(TypeError):
        RushAnalyticsClient("k", "https://example.org")
