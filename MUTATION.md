# Mutation survivors

Tool: cosmic-ray 8.9.0 on `src/rush_analytics`, **full run** at `53a8933`, Python 3.14.7, per-mutant limit 60 s, baseline `pytest` passed first (100 tests): **314 listed, 201 killed, 113 survived, 0 timeouts, 0 without a test run.** (An earlier note counting 5 timeouts among the killed came from rounds 3 and 4 and is replaced by this run; a first pass on Python 3.12 gave the same 201 and 113.)

| Class | Count | Mutants | Reason |
|---|---|---|---|
| equivalent | 110 | annotation changes | Never evaluated because of `from __future__ import annotations` |
| equivalent | 3 | three comparisons on one line of `_delay` | `attempt >= retries` to `==`: negative `retries` is rejected and `attempt` counts up by one. `!= "GET"` to `is not`: interned literal. `!= "GET"` to `>`: the only methods are GET and POST (all reasoned, not proven) |
| logging-only | 0 | | |
| unreachable | 0 | | |
| needs-a-slow-test | 0 | | |
| needs-network | 0 | | The client is untested against the live API (no key); a live test would add rows, not remove survivors |

## Survivors read from the results database (all 113, by line of `client.py`)

| Lines | Count | What | Class |
|---|---|---|---|
| 150, 166, 167, 168, 186, 187, 259, 303 | 88 | the union operator replaced by another operator in a `X \| None` parameter annotation (11 each) | annotation: `from __future__ import annotations` (line 14) stops it being evaluated, so it survives on 3.12 and 3.14 alike |
| 218 | 22 | the same, on the two annotations of `_delay` (`int \| None`, `float \| None`; 11 each) | annotation |
| 225 | 3 | `attempt >= self._retries` to `==`; `request.method != "GET"` to `is not` and to `>` | equivalent (see above); none is a real gap |

88 + 22 = 110 annotation mutants, plus 3 equivalent = 113. `_delay` is called only from the four retry sites, with `attempt` counting up from 0, so it never exceeds `retries`; the method is always the literal `"GET"` or `"POST"`. No test was added: a test that calls the private `_delay` with an impossible `attempt` would only pin the mutant, not a README claim.

Counts at `53a8933`; later commits to `04acc03` change only `MUTATION.md` and `ROADMAP.md` (no `src`, no tests).

## Rerun at `097a6c4` (2026-12-25)

cosmic-ray 8.9.0 on `src/rush_analytics`, Python 3.14.7, one worker, per-mutant limit 60 s, baseline `pytest` passed first (106 tests): **314 listed = 311 killed + 3 survived + 0 timeouts recorded** (timeouts unconfirmed: the results database holds no timeout outcome, which is not a proof that none occurred), 0 without a test run. Was 201 killed and 113 survived at `53a8933`.

The 110 annotation mutants are now killed by `tests/test_annotations.py` (added in `097a6c4`; `from __future__ import annotations` stops them being evaluated otherwise). That file was seen red by hand on `int | None` to `int ^ None` at `client.py` 150 (`project_ids`) and 218 (`_delay`), 2 of 2 tests failing each time, before this run.

The 3 left are the same three on `client.py` line 225 (`attempt >= self._retries` to `==`; `request.method != "GET"` to `is not` and to `>`), reasoned equivalent, not proven (reasons in the table above).

Counts at `097a6c4`; later commits: this file only.

## Mutants listed per module (2026-12-27 06:5xZ, `cosmic-ray init` 8.9.0 on `src/rush_analytics` at main `ed63645`)

Total 314 (the same as the full run at `53a8933`: the code did not change since). Count of `mutation_specs` rows per module path, with a control in the same query; the earlier runs' own result databases were not kept, so this reads the listing, not those runs' reports.

```
(src/rush_analytics/__init__.py, 0)
(src/rush_analytics/errors.py, 1)
(src/rush_analytics/client.py, 313)   <- control, N > 0
```

`__init__.py` has no mutation site (imports and `__all__`); it is listed, not skipped. The one `errors.py` mutant is killed (the survivors table above is all in `client.py`).
