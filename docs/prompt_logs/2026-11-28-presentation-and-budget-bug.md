# 2026-11-28 — Demo presentation, and the per-item budget bug

## Excerpt 1 — Presentation plan

**Request:** "We need to make a presentation (it can be a PDF presentation). It needs to
contain our safety harness … our web ui and the techniques used, our workflow/pipeline, how we
stay within the rules of the project, and our problem statement." Ten clarifying questions came
first (format, length, language, what "safety harness" covers, screenshots, numbers, names).

**Agent output (trimmed):** a 20-slide plan at about 1 minute per slide. It covered a replay eval
on `design`, a capture of the exact S6/S8 requests for PS 93/26 in replay mode (no new model
calls), English UI screenshots taken with headless Chrome, and an HTML deck printed to PDF in
`docs/presentation/`.

**Kept / corrected:**
- Corrected by the team: "1 minute per slide is a bit optimistic, make it 2 minutes per
  slide." The agent cut the plan to 10 slides and merged topics: the problem went onto the title
  slide, and the context-engineering detail moved into the pipeline slide.
- Kept: the screenshots were taken while the export gate was still blocked, so no items were
  approved and `briefer.sqlite` stayed byte-identical. Every screenshot was checked for personal
  names first.
- Noted by the agent, not in the plan: it created an extra offline replay run
  (`runs/20261128-235706-64a402`) because the existing 29.09 run had only one item.

## Excerpt 2 — "The safety works" corrected to "an unintended bug"

**Agent output (first deck, slide 9):** "Described collapsed because the budget fired: PS
93/26 used its 60k tokens, the run stopped calling the model, 5 of 6 items ended
`draft_incomplete`. **The safety works**; the budget is too tight." It also reported that the
24.11 live described run (recall 0.05, 114 calls) differs from replay (0.01, 80 calls), with the
cause "not yet explained".

**Team correction:** "We could add the token budget as a hidden bug or an unintended bug.
Could you try and dive deeper into why replay lies."

**What the investigation found** (from `run_log.jsonl` of the live run `20261124-115743` and the
replay run `20261128-235456`, and from `pipeline.py` / `llm/client.py`):
1. Pointwise S8 repeats the item description in every call. Described costs about 1,500 tokens per
   call against about 1,230 for titles only, so PS 93/26 reaches 59,952 of its 60,000-token item budget.
2. `except BudgetExceeded` in `pipeline.py` sets the run-wide `shared.budget_hit` for the
   per-item cap as well. Every item that starts later is marked `draft_incomplete`. The plan
   (§8.3) intends a run-wide stop only for the run budget.
3. Items run on two worker threads (`ITEM_WORKERS = 2`), and the flag is checked only when an
   item starts. Live: PS 94/26 finished at 12:01:40.8 and the flag was set at 12:01:42.9, so
   PS 95/26 started in the gap and ran (34 calls, 20 extracts). Replay: PS 94/26 finished
   0.15 s after the flag, so PS 95/26 was skipped. PS 93/26 and PS 94/26 have identical calls
   and tokens in both runs, so replay reproduces model answers but not scheduling.

**Kept / rejected / deferred:**
- Rejected: the agent's framing "the safety works". The run-wide stop on a per-item overrun
  was never designed. It is presented as an unintended bug found by our own evaluation
  (new slide 10).
- Deferred by team decision: the code fix. Planned repair: a per-item overrun ends only that
  item; the run budget keeps the run-wide stop; a unit test with two items where one overruns;
  make replay order-independent (run items in order, or check the flag before every call);
  re-run both styles, live and replay.
- Added at the team's request: future work on learning from the organiser's review actions
  (keep, remove, reorder, approve, reject). These become preference pairs for the S8 judge
  (RLHF, for example DPO, or a reranker), with guardrails: the IDs-only rule stays, gold labels
  never enter training, and real-document review data needs a GDPR check.

**Lesson:** a deterministic replay cache does not make a multi-threaded run deterministic.
The agent's first reading ("the safety works") was wrong.
