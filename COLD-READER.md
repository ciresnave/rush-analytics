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

## Stop rule and round counts (agreed with pm-ants 2026-12-24)
Stop when a round yields 0 new hard contradictions and every remaining guess is README-answered, vendor-side or unimplemented. Guesses per round (cap 25 per reader, round 1 reader capped differently): round 1 = 21, round 2 = 25, round 3 = 25. Text edited after round 3 gets a narrow Haiku check (labelled narrow), not a round 4.

## Narrow check after round 3 (Haiku, edited sentences only; not a README round)
Found and fixed in the README: ambiguous wording only (rush "your key" and how `retries` counts tries; eeclouds a null-only file (now stated, test added, RED on a hand break) and "any other system"; eepythontools naive-input failure points and the nesting-depth wording; pypilib which methods are excluded; p2s "that file" and Poetry's table named). The sentences changed by these fixes are untrialled.

### Round 6 (fresh Sonnet readers, README-only copy, then a Sonnet code check; not independent), 2026-12-27
Round 6 (25 guesses; A/B/C/D 12/7/6/0, plus 1 D sentence). A = README already answers it or not a real doubt; B = README silent on behaviour a user needs; C = taste or not checkable; D = README sentence wrong against the code. D sentence: "apart from ValueError, every error derives from RushAnalyticsError" (TypeError for a non-integer id and RuntimeError after `close()` also escape it). B fixed: `status` for any type and id, `transport` types, `project_ids`, `competitor`, slash in AI-tracker reports, reference lists from the host root, error class siblings. Also: the 403 causes checked against the vendor swagger.json (bad key removed). Each B/D has a test, red by hand. Round 7 not yet run.

### Round 7 (fresh Sonnet readers on the round-6 README, then a Sonnet code check; not independent), 2026-12-27
Round 7 (25 guesses; A/B/C/D 5/17/2/1). The one D (the API key is in the query string only for GETs; POSTs carry it in the JSON body) is fixed with a test red by hand. Its B items were triaged afterwards: NEED (an error at the API boundary, a default, a unit, a return shape, a side effect) got a README sentence and a test red by hand; TRIVIA (a docstring or the README already answers it) were reclassified C with the reason. The two passes shared a method (both Sonnet).

### Round 8 (fresh Sonnet readers on the post-round-7 README, then a Sonnet code check; not independent), 2026-12-27
Round 8 (25 guesses by table row; A/B/C/D 7/12/6/0). Stopped at round 8, not converged; last edits not re-read. Round-8 B items are not fixed. The checker total line says B=11 but its table rows give 12.
