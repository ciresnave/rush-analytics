# Roadmap

This document outlines the planned features and improvements for the Rush Analytics Python Client.

## Short-Term Goals (1-2 Weeks)
- Badges: build status, coverage and licence are in `README.md` and live (read 2026-12-24T22:15 UTC: Pages 200, `coverage-badge.json` 99%, badge SVG 200, a nonexistent file on the same host 404; last `main` run of `ci.yml` success at b683cd5). The PyPI version badge waits for the publish (PM).
- Publish the library to Test PyPI for validation.

## Mid-Term Goals (1-2 Months)
- Documentation is hosted on GitHub Pages (`https://ciresnave.github.io/rush-analytics/`, built by `ci.yml` `deploy-docs` on every push to `main`; Pages enabled, workflow build type). Done.
- Publish the library to the official PyPI repository.

## Quality
- A fresh reader given only the README uses the client with no guesses.
- Keep dependencies at their latest versions and the newest Python in CI.
- Sweep open issues and PRs weekly until each has a disposition.
- Mutation test the client and record the tool and baseline. Baseline 2026-12-24: cosmic-ray 8.9.0 on `src/rush_analytics`, 182 of 314 mutants killed (equivalent mutants not removed). Round 1 (2d70589): 189 of 314 killed, 125 survived; 5 timeouts are counted as killed (limit 60 s, suite about 3 s). 110 survivors are annotation changes, never evaluated because of `from __future__ import annotations` (equivalent). Round 2 (e1359c9): 196 of 314 killed, 118 survived (5 timeouts counted as killed). Rounds 3 and 4: 201 of 314 killed, 113 survived: 110 annotation changes and three comparisons on one line of `_delay`, all equivalent (reasoned): `attempt >= retries` to `==` (negative `retries` is rejected and `attempt` counts up by one), `!= "GET"` to `is not` (interned literal) and to `>` (the only methods are GET and POST). **Full run at 53a8933 (Python 3.14.7): 314 listed, 201 killed, 113 survived, 0 timeouts; supersedes the rounds above; classes in MUTATION.md.**

## Long-Term Goals (3+ Months)
- Build a community around the library by encouraging contributions and feedback.