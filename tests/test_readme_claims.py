"""README claims that no other test held: its lists, its floor, and the absence of pacing."""

import re
import tomllib
from pathlib import Path

import httpx

import rush_analytics.client as client_module
from rush_analytics import RushAnalyticsClient

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")


def listed_after(label: str) -> set[str]:
    """The backticked words after ``label`` in the README's call table, on its own row."""
    (row,) = [line for line in README.splitlines() if line.startswith(f"| `{label}(")]
    notes = row.split("|")[2].split(":", 1)[1]
    return set(re.findall(r"`([^`]+)`", notes)) - {"competitor"}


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
