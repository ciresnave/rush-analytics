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

