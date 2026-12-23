# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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
