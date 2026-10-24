# Holdout Protection Policy

**Owner decision:** OWNER_DECISION_RECORD_001  
**Selection period:** through 2023-12-31  
**Holdout start:** 2024-01-01  
**Permitted holdout evaluations:** exactly one  
**Current access count:** 0

The holdout must remain untouched until the candidate is frozen. After
freezing, one evaluation may be performed. Every attempted access, including
the authorized evaluation, must be recorded in `holdout_access_log.csv` with
the date/time, actor, purpose, candidate-freeze reference, and outcome.

No parameter selection, candidate comparison, model modification, or other
tuning may use holdout observations. An attempted or completed access consumes
the single permitted evaluation; no rerun is allowed. The WS5 input loader
checks date columns first and rejects a file crossing the boundary before
loading its price values. It also rejects any configured stress-panel window
that extends beyond 2023-12-31.

The access log currently contains only its header. No holdout data was accessed
when this policy and decision record were created. The holdout is protected
from this point forward and may not represent a pristine historical holdout.
