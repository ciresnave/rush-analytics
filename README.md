# Rush Analytics Python Client

[![Build Status](https://github.com/CireSnave/rush-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/CireSnave/rush-analytics/actions)
[![Coverage](https://img.shields.io/endpoint?url=https://ciresnave.github.io/rush-analytics/coverage-badge.json)](https://ciresnave.github.io/rush-analytics/)
[![License](https://img.shields.io/github/license/CireSnave/rush-analytics)](LICENSE)

A Python client, sync and async, for version 2 of the Rush Analytics API. It is not made or endorsed by Rush Analytics.

Documentation: <https://ciresnave.github.io/rush-analytics/>

## Installation

Python 3.12 or later. Not yet on PyPI; install from a checkout (the distribution is named `rush-analytics`, the import `rush_analytics`):

```bash
pip install .
```

## Usage

```python
from rush_analytics import RushAnalyticsClient

with RushAnalyticsClient("your_api_key") as client:
    project = client.create_top10(
        name="My project",
        depth=10,
        searchEngine="Google",
        region={"type": ".de", "id": 1003854, "lang": "de"},
        keywords=["example keyword"],
    )
    print(client.status(project["type"], project["id"]))
    print(client.result("top10", project["id"]))
```

Creating a project uses your plan's limits. The `create_*` methods take the
field names of the [vendor's API reference](https://app.rush-analytics.com/apiv2/doc/)
as keyword arguments; `apikey` is added for you, and one you pass is replaced by the client's key.

`AsyncRushAnalyticsClient` (also imported from `rush_analytics`) has the same methods; await each one and use `async with`. An argument error (an unknown `kind` or `report`, or a missing `competitor`) is raised by the call itself, before there is anything to await; failures from the network or the API surface when you await.

Both are built as `RushAnalyticsClient(api_key, *, base_url=..., timeout=30.0, retries=2, transport=None)`. Everything after the key is keyword-only; an empty key or a negative `retries` raises `ValueError`. `base_url` defaults to `https://app.rush-analytics.com/apiv2` (a trailing slash is dropped); `timeout` is in seconds and is applied to each of httpx's connect, read, write and pool waits separately, so it is not a total for the request. `transport` is an `httpx.BaseTransport` for the sync client and an `httpx.AsyncBaseTransport` for the async one, such as `httpx.MockTransport` in tests. A client made without `with` is closed with `close()` (`await aclose()` for the async one).

Every method except the reference lists returns the decoded JSON exactly as the
vendor sent it; the client does not check or reshape it, so a failure reported
with status 200 is returned like any other reply. The fields of those replies,
including how `status` shows that a project is finished, are in the vendor's API
reference; this client has not been run against the live API.

| Call | Notes |
|---|---|
| `status(project_type, project_id)` | `project_type` is the number in the `type` field of a `create_*` reply; `status` is a plain GET, so it works for any type and id you know, not only a project created in this session |
| `balance()`, `project_ids(project_type=None)` | `project_ids()` leaves `projecttype` out; a given `project_type` is sent as `projecttype` |
| `update_rank_tracker(project_id)` | a POST |
| `result(kind, project_id)` | `kind`: `fpp`, `top10`, `indexation`, `suggest`, `wordstat`, `adwords` |
| `rank_tracker_result(report, project_id, page=1, *, period_start=None, period_end=None, competitor=None)` | `report`: `dynamic`, `visibility`, `competitors`, `regions`, `positions_history`, `urls_history`, `snippets_history`, `competitors_visibility`, `competitors_leaders`, `competitors_positions` (needs `competitor`), `compare_regions` |
| `ai_tracker_result(report, project_id, *, period_start=None, period_end=None)` | `report`: `brand`, `sources`, `competitors/brands`, `competitors/domains` |
| `gds(report, project_id)` | Google Data Studio feeds: `schema`, `positions`, `tops`, `competitors_visibility`, `visibility` |
| `languages()`, `google_regions()`, `yandex_regions()`, `frequencies()` | `list[str]`; need a client, but the key is not sent; fetched from the host root (`<scheme>://<host>/apiLanguages.php`, not under the path of `base_url`), then split on `<br>` into stripped, non-empty lines |

As the vendor's API reference describes it (this client does not check it), results of a project created with `create_fast_positions` are `result("fpp", id)`;
with `create_top10`, `create_indexation`, `create_suggest`, `create_wordstat` or
`create_adwords`, `result` with the same name as `kind`; with
`create_rank_tracker`, `rank_tracker_result`; with
`create_ai_results_tracker`, `ai_tracker_result`.

An unknown `kind` or `report` raises `ValueError` before anything is sent. Pass an `ai_tracker_result` report as written, slash included: `ai_tracker_result("competitors/brands", project_id)`.

`period_start` and `period_end` are strings sent as given, in the vendor's format; `None` leaves them out. `competitor` is sent as given in the `competitor` query parameter; an empty string counts as missing.

| Methods | Purpose |
|---|---|
| `create_rank_tracker`, `create_fast_positions`, `create_top10`, `create_indexation`, `create_suggest`, `create_wordstat`, `create_adwords`, `create_ai_results_tracker` | Create a project |
| `update_rank_tracker` | Collect new positions for a rank tracker project |
| `status`, `balance`, `project_ids` | Project status and account |
| `result`, `rank_tracker_result`, `ai_tracker_result`, `gds` | Results |
| `languages`, `google_regions`, `yandex_regions`, `frequencies` | Public reference lists, as text lines |

## Errors

Import the exceptions from `rush_analytics`. Apart from `ValueError` or `TypeError` for bad
arguments (such as a non-integer id) and `RuntimeError` for a call after `close()`, every error derives from `RushAnalyticsError`. Any other non-2xx status
raises `APIError` itself, which has `status_code` and `body`. Its subclasses are
`BadRequestError` (400), `ForbiddenError` (403: plan without API
access, expired subscription or no free threads, as the vendor lists them), `NotFoundError` (404),
`RateLimitError` (429) and `ServerError` (5xx). `TransportError` and `ResponseError` are direct subclasses of `RushAnalyticsError`, as is `APIError`; the status errors above subclass `APIError`. `TransportError` means no
response arrived; `ResponseError` means the body was not JSON. `APIError.body` is the reply text, stripped, with your API key replaced by `***`, cut at 500 characters; a status not listed above (401, or a redirect such as 302, which is not followed) raises `APIError` itself.

GET requests are retried up to `retries` times (default 2: `retries + 1` tries in all, so three here, after waits of 1 s, then 2 s, doubling each time) on 429, 5xx and transport errors; `retries=0` turns retrying off. A `Retry-After` header is not read. POST requests
are never retried, so a project is not created twice. The vendor allows one
request per second; the client does not pace your calls.

## API key safety

GET requests carry the key in the query string; POST requests (`create_*`, `update_rank_tracker`) carry it in the JSON body, not in the URL. This package keeps it out of its
exceptions, but `httpx` logs full request URLs at `INFO` level, so GET keys show there: if you enable
`INFO` logging, raise the `httpx` logger to `WARNING`.

## Development

```bash
uv sync
uv run ruff check
uv run pytest
```

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
