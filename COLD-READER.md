# Cold-reader trial (2026-12-24)

Reader: a fresh model agent given the README text only, no tools, no code: a README trial. README text edited after it is **untrialled**. One line per guess; **fixed** = the README now says it.

1. Pip name: **fixed** (distribution `rush-analytics`, import `rush_analytics`; test).
2. `create_*` reply fields: left (the vendor's; stated).
3. `balance()` return type: left (the vendor's JSON; stated).
4. `status` type number vs `result` kind string: left (stated: `project_type` is the number in the `type` field of a `create_*` reply).
5. How `status` shows a finished project: left (the vendor's reference; stated).
6. Detecting a failure returned with status 200: left (stated that it is returned like any reply; the vendor's fields say).
7. Required fields per `create_*`: left (the vendor's reference).
8. Valid `region` values: left (the vendor's reference).
9. Valid kwargs of the other `create_*`: left (the vendor's reference).
10. `apikey` passed by hand: **fixed** (replaced by the client's key; test).
11. `project_ids(None)` and the valid types: left (None omits the filter; the types are the vendor's).
12. Date format of `period_start`/`period_end`, page numbers: **fixed** for the format (strings as given, `None` omits; test); the page count is the vendor's.
13. `competitors/brands` passed literally: left (it is a report name in the list).
14. `update_rank_tracker` return value: left (the vendor's JSON).
15. Reference-list lines stripped or not: left (stated "as text lines"; the code strips; a line-level claim not worth a sentence).
16. Async import path and `aclose`: **fixed** (imported from `rush_analytics`; `aclose` is lifecycle, left).
17. Constructor options (timeout, base URL, retries): **fixed** (signature and defaults; test).
18. Retries: **fixed** (three tries in all, after 1 s and then 2 s; test).
19. `ResponseError` for the text reference lists: left (it applies to JSON methods; the lists return text).
20. `ValueError` for a bad `project_type`: left (only `kind` and `report` are checked, as stated).
21. Whether `APIError.body` holds the key: left (stated: the key is kept out of exceptions).
Contradictions it saw: none hard; "not run against the live API" next to detailed retry and error behaviour (stated as such: the behaviour is tested against a fake server).

## Narrow check (Haiku, 2026-12-24)

Label: a narrow check of the 6 edited sentences only (text pasted, no tools), not a README trial. No hard conflict; one tension: "retried twice" against configurable `retries`. The README now says retried up to `retries` times (default 2, waits doubling from 1 s, `retries=0` turns it off; test `test_a_get_is_tried_retries_plus_one_times_with_doubling_waits`, red when the wait is changed). Text after this is untrialled. Left as the vendor's or obvious: the date format, `Retry-After` (not read), whether `async with` is required (it closes the client), what `transport` accepts (an httpx transport).

## Round 2 (fresh Sonnet, README only, 2026-12-24)
Reader guesses were checked against the code; the answerable ones are now README sentences, each with a test that fails when the behaviour is changed by hand. Left: guesses the README already answers (the reader guessed right), vendor-side questions, and behaviour not worth a sentence (thread-safety of the shared session, `Retry-After` is stated not read). A round 3 is needed to confirm no answerable guess remains; the text edited after round 2 is untrialled.

## Round 3 (fresh Sonnet, README-only file, 2026-12-24; the reader opened a README-only copy with Read, not pasted text)
Again ~22-25 guesses each (the reader fills its cap). Fixed: contradictions the reader named (pypilib `summary()` wording; eepythontools exception bullet and TimeOut `TypeError` points; p2s "stops at that file" and `dynamic`); eeclouds passed-file name, order, empty file, safe YAML, Windows without `LOCALAPPDATA`; rush redirects. Left: guesses the README already answers, vendor-side questions (rush), and unimplemented commands (eeclouds). Not converged to "none": the cap of 25 means a reader never reports none while any marginal guess exists. The text edited after round 3 is untrialled.
