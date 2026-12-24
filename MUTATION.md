# Mutation survivors

Tool: cosmic-ray 8.9.0 on `src/rush_analytics`, rounds 3 and 4: 201 of 314 killed, 113 survived (5 timeouts counted as killed, limit 60 s).

| Class | Count | Mutants | Reason |
|---|---|---|---|
| equivalent | 110 | annotation changes | Never evaluated because of `from __future__ import annotations` |
| equivalent | 3 | three comparisons on one line of `_delay` | `attempt >= retries` to `==`: negative `retries` is rejected and `attempt` counts up by one. `!= "GET"` to `is not`: interned literal. `!= "GET"` to `>`: the only methods are GET and POST (all reasoned, not proven) |
| logging-only | 0 | | |
| unreachable | 0 | | |
| needs-a-slow-test | 0 | | |
| needs-network | 0 | | The client is untested against the live API (no key); a live test would add rows, not remove survivors |

