# Rush Analytics Python Client

[![Build Status](https://github.com/CireSnave/rush-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/CireSnave/rush-analytics/actions)
[![Coverage](https://img.shields.io/endpoint?url=https://ciresnave.github.io/rush-analytics/coverage-badge.json)](https://ciresnave.github.io/rush-analytics/)
[![License](https://img.shields.io/github/license/CireSnave/rush-analytics)](LICENSE)

A Python client, sync and async, for version 2 of the Rush Analytics API. It is not made or endorsed by Rush Analytics.

Documentation: <https://ciresnave.github.io/rush-analytics/>

## Installation

Python 3.12 or later. Not yet on PyPI; install from a checkout:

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
as keyword arguments; `apikey` is added for you.

`AsyncRushAnalyticsClient` has the same methods; await each one and use
`async with`.

| Methods | Purpose |
|---|---|
| `create_rank_tracker`, `create_fast_positions`, `create_top10`, `create_indexation`, `create_suggest`, `create_wordstat`, `create_adwords`, `create_ai_results_tracker` | Create a project |
| `update_rank_tracker` | Collect new positions for a rank tracker project |
| `status`, `balance`, `project_ids` | Project status and account |
| `result`, `rank_tracker_result`, `ai_tracker_result`, `gds` | Results |
| `languages`, `google_regions`, `yandex_regions`, `frequencies` | Public reference lists, as text lines |

## Errors

Every error derives from `RushAnalyticsError`. `APIError` subclasses are
`BadRequestError` (400), `ForbiddenError` (403: bad key, plan without API
access, expired subscription or no free threads), `NotFoundError` (404),
`RateLimitError` (429) and `ServerError` (5xx). `TransportError` means no
response arrived; `ResponseError` means the body was not JSON.

GET requests are retried twice on 429, 5xx and transport errors. POST requests
are never retried, so a project is not created twice. The vendor allows one
request per second; the client does not pace your calls.

## API key safety

The API takes the key in the query string. This package keeps it out of its
exceptions, but `httpx` logs full request URLs at `INFO` level: if you enable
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
