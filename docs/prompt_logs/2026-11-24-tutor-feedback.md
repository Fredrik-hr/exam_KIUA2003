# 2026-11-24 — Tutor feedback: missed passages are not reviewable

**Request:** the tutor's comments were added as `comments.txt`. Three strengths (original
idea with a clear need; hallucination prevented by design; honest, diagnostic evaluation) and
one area to improve: *"Missed passages are not reviewable. The reviewer sees only what was
selected, so a passage that was never retrieved stays invisible."*

**Agent first checked the claim against the code.** It held: the review UI could only
remove, restore and reorder selected extracts. The S7 candidates existed only as IDs in
`run_log.jsonl`, and nothing that was never retrieved could be seen at all.

**Ten clarifying questions; the team accepted the defaults:** fix it in the system and in the
report; list S7 hits that S8 left out ("Andre treff som ikke ble valgt", collapsed); keyword
(BM25) search over the item's segments, no model calls; per-section hit/no-hit list; log and
audit additions but never write to `labels/`; additions pass V1–V7 and are labelled in the
brief and PDF; retrieval fixes (bookmark scoping, section paths) stay a separate task; add a
measure to `results.md` without a new live run; work on `design`; the agent drafts the
report paragraph.

**Agent output (trimmed):** S11 `review_pool.py`. The pipeline writes per item the other
hits and a coverage table, and once per run the privacy-screened documents (indexable,
non-heading segments only). The item page gets three collapsed blocks and a *Legg til*
action that builds the extract with `assemble.extract_for` (text copied from the segment),
runs V1–V5 and V6, and refuses it with the failing check if any fails. `found_via` gets
`reviewer:other_hit|search`. In the harness, `missed_breakdown` puts each gold passage in
one tier: selected → other hits → search only → unreachable.

**Kept / corrected / rejected:**
- Kept: no model text anywhere in the new path. An addition from search records no
  `matched_query`, so the reviewer's search terms never enter the brief. Searches are not
  logged, because terms could contain names.
- Corrected by the agent during the work: pool files first went to `<case>.pool.json` next to
  the briefs, but `eval/judge.py` reads every `*.json` there as a brief. They moved to a
  `review_pool/` subfolder rather than changing the judge.
- Corrected: a test search on a two-paragraph fixture returned nothing. This is a BM25 quirk
  (a word in exactly half of a two-document corpus gets IDF 0), not a bug, so the test got a
  larger fixture.
- Found, not fixed: offline replay no longer reproduces S8 on the real meeting, because the
  committed cache has no answers for the category prompt. S6 and S7 still replay, so the
  breakdown was computed from the 28.10 run logs instead.
- Found: on the real meeting, 71 of 83 gold passages are now reviewable, against 8 / 16 in
  the brief. All 12 unreachable passages sit where the parsed segment text is not verbatim on
  its page, and V1 would refuse those anyway. Smoke test on PS 93/26: 37 of 40 other hits
  pass the checks; the refused ones failed V1 (2) and V2 (1).
- Not changed: `meeting_export.py`. Every renderer already goes through `assemble.why()`, so
  the *lagt til av saksbehandler* label reaches the PDF without it.
