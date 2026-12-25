# README claims and the tests that hold them

Checked 2026-12-24 against this branch. Tests are in `tests/`; `test_client.py` is abbreviated `tc`, `test_mutation_survivors.py` `tms`, `test_readme_claims.py` `trc`. (The three file names count as test names in a name check; they are files, not functions.)

| README claim | Test |
| --- | --- |
| Sync and async client with the same methods; `async with` | `tc::test_async_client`, `tc::test_async_client_has_the_same_endpoint_methods` |
| Python 3.12 or later | `trc::test_the_readme_python_floor_matches_requires_python`; CI matrix 3.12/3.13/3.14/3.15 (read, not a test) |
| `create_*` take the vendor's field names as keywords; `apikey` is added | `tc::test_create_routes` |
| Every method except the reference lists returns the decoded JSON as sent; a failure with status 200 is returned | `tc::test_get_routes`, `tc::test_create_routes`, `tc::test_a_failure_reported_with_status_200_is_returned_as_is` |
| The call table: `status`, `balance`, `project_ids`, `update_rank_tracker` (a POST), `result`, `rank_tracker_result`, `ai_tracker_result`, `gds` | `tc::test_get_routes`, `tc::test_update_rank_tracker` |
| The kinds and reports listed in the table are the ones the client accepts | `trc::test_the_readme_lists_the_kinds_and_reports_the_client_accepts` |
| `competitors_positions` needs `competitor`; the others do not | `tc::test_bad_arguments_send_nothing`, `tms::test_only_the_competitors_positions_report_needs_a_competitor` |
| Reference lists send no key | `tc::test_reference_lists_send_no_key` |
| Reference lists are `list[str]` of text lines | `tc::test_reference_lists_send_no_key` (also asserts the returned value equals a list of strings) |
| An unknown `kind` or `report` raises `ValueError` before anything is sent | `tc::test_bad_arguments_send_nothing` |
| The methods table names every public method | `trc::test_the_methods_table_names_every_public_method` |
| Which `result` / `rank_tracker_result` / `ai_tracker_result` reads which `create_*` project | not a claim of this client: the README now attributes it to the vendor's API reference and says the client does not check it |
| Exceptions importable from `rush_analytics`; all derive from `RushAnalyticsError` apart from `ValueError` | `tc::test_every_exported_error_derives_from_the_base` |
| Status to exception: 400, 403, 404, 429, 5xx; any other non-2xx raises `APIError` itself with `status_code` and `body` | `tc::test_error_statuses_never_carry_the_key` |
| `TransportError` means no response; `ResponseError` means the body was not JSON | `tc::test_transport_error_hides_the_key`, `tc::test_non_json_success` |
| GET is tried `retries` + 1 times (default 2 retries, waits doubling from 1 s, `retries=0` turns it off) on 429, 5xx and transport errors | `trc::test_a_get_is_tried_retries_plus_one_times_with_doubling_waits`, `tc::test_get_is_retried`, `tc::test_retries_are_bounded` (a 4xx other than 429 is not retried: `tc::test_client_errors_are_not_retried`, `tms::test_other_client_errors_are_not_retried`) |
| POST is never retried | `tc::test_post_is_never_retried` |
| The client does not pace your calls | `trc::test_the_client_does_not_pace_successful_calls` |
| The key is kept out of exceptions (and the repr) | `tc::test_error_statuses_never_carry_the_key`, `tc::test_transport_error_hides_the_key`, `tc::test_repr_hides_the_key` |
| `httpx` logs full URLs at INFO | `tc::test_httpx_logs_the_key_at_info` |
| Not run against the live API; the vendor allows one request per second; Not on PyPI | not testable here (statements about the vendor and the release state) |
| Constructor signature and defaults; an empty key or negative `retries` raises `ValueError`; keyword-only after the key | `trc::test_the_constructor_defaults_and_checks_in_the_readme` |
| A hand-passed `apikey` is replaced by the client's key | `trc::test_a_key_passed_as_a_field_is_replaced_by_the_clients` |
| Periods are sent as given and `None` leaves them out | `trc::test_periods_are_sent_as_given_and_none_leaves_them_out` |
| An unlisted status raises `APIError` with a body cut at 500 characters and scrubbed of the key; a redirect is not followed | `trc::test_an_unlisted_status_raises_apierror_itself_with_a_scrubbed_body`, `trc::test_a_redirect_is_not_followed_and_raises_apierror`, `tms::test_error_body_is_cut_at_500_characters` |
| `Retry-After` is not read | `trc::test_a_retry_after_header_is_not_read` |
| The base URL drops a trailing slash; `close` exists | `trc::test_the_default_base_url_drops_a_trailing_slash_and_close_exists` |
| An argument error raises from the call, before anything is awaited (async client) | `trc::test_the_async_client_raises_argument_errors_at_the_call` |
| Development commands | not tested (commands, not behaviour) |

Untested: 0. Not testable or not tested: 3 rows (the vendor mapping, vendor and release statements, development commands).
