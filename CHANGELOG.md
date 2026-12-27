# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## 0.2.3 - 2026-12-27 (allocated by pm-assist; lock refresh, patch)

- Dependency lock refresh only.

## [0.2.2] - 2026-12-26 (allocated by pm-assist; additive docs and coverage, patch)

### Changed
- README lists every call's signature, accepted values and return behaviour.
- CI fails below 95% coverage and pins its actions by commit.

## [0.2.1] - 2026-12-23 (allocated by pm-assist; additive docs and coverage, patch)

### Added
- Documentation site on GitHub Pages and a test coverage badge.

## [0.2.0] - 2026-12-23 (allocated by pm-assist; breaking rebuild of the never-published 0.1.0 client, pre-1.0 minor bump)

No version has been released.

### Changed
- **Breaking:** rebuilt against the vendor's version 2 OpenAPI document. The
  earlier code called routes that are not in it, and its GET requests raised
  `TypeError`. `RushAnalyticsAPI` and `AsyncRushAnalyticsAPI` are replaced by
  `RushAnalyticsClient` and `AsyncRushAnalyticsClient`.
- The package now lives in `src/rush_analytics`; `httpx` is the only dependency.

### Added
- Every route in the vendor's document, typed errors, retries for GET requests,
  tests and CI.
