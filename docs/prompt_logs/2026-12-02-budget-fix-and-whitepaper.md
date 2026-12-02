# 2026-12-02 — Budget-scope repair and white-paper revision

**Request:** review the exam white-paper draft against the course brief, then: fix the per-item
budget bug with tests and a replay, run the offline evaluation with the local PDFs so Appendix B
includes the county case, and rewrite the sections affected by the Compulsory 2 feedback.

**Agent review (excerpt):** the draft said "this revision supplies no validated measure" of
passages a reviewer can reach, and the reflection proposed building a reviewer search as future
work. The agent pointed out that `review_pool.py` and `missed_breakdown` exist and that
`docs/results.md` records 71/83 reachable gold passages.

**Correction found while preparing the branch:** the reviewer pool was in a local commit
(`aff0ff8`, 25.11) that had never been pushed. The pinned revision `989e4d1` in the draft did
*not* contain it, so the draft's sentence was true for what it cited. The paper now cites the
`exam` tag instead of `989e4d1`.

**Team decisions:**
- No feedback was received on the video presentation (the team could not attend the demo
  sessions), so the paper responds to the Compulsory 2 review instead. The agent's placeholder
  asking for "observations in front of the audience" was replaced.
- Budget fix only (not the export-after-halt bug); that stays an open item in §8.
- Submission on a new branch `exam-submission`, tag `exam`; `design` merged into `main`.

**Repair:** `BudgetExceeded.scope`; shared run flag only for run scope. Tests:
`tests/unit/test_budget_scope.py` (both worker orders) and two checks in `test_llm_safety.py`.
Checked the tests against the unrepaired pipeline: the two item-order tests fail.

**Rejected / not done by the agent:** the agent proposed recording the missing local-model answers
in the background; the tool's permission check blocked the long-running `record` evaluation, so
the team runs it by hand.
