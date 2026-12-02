# Speaker notes — Agenda Brief Builder (about 22 min, 11 slides, about 2 min each)

Deck: `deck.html` (source), `presentation.pdf` (print). Numbers come from the replay eval of
28.11.2026 (`eval/runs/20261128-235456/`, gitignored) and `docs/results.md`.

## 1 · Title and problem
- Introduce Member A and Member B, Group 9.
- Concrete case: Fylkesutvalget 29.09.2026. There are six open items, but the papers arrive as one 1,319-page PDF bundle.
- An agenda item is often just a title. The figure being decided, or the passage a recommendation refers to, is somewhere in that bundle.
- Two users: the secretariat that prepares the meeting, and the representatives who read the result.
- Stress the boundary: we copy text, we never summarise, and the brief is a supplement to the documents.

## 2 · Definition of success
- Walk through the real extract: segment ID, physical page and printed label, section path, deep link, category, and the search phrase that found it.
- Design principle: the model only returns IDs and code copies the text, so every extract is verbatim by construction.
- V1–V7 are mechanical checks. An extract that fails V1–V5 is removed and logged, never shown.
- Quality is recall and precision against gold passages. Each case runs twice (titles only and described), because real agendas often have only titles.

## 3 · Pipeline
- Twelve stages: S0–S10 run without a person once an `agenda.yaml` lands in `inbox/` (watcher), and the run stops at "awaiting review".
- Only S6 (understand the item) and S8 (judge relevance) use a model. S7b is new on this branch: the proposed decision (innstilling) is found by code.
- Context engineering: each call gets only what it needs. S8 sees one segment at a time, wrapped in untrusted tags. No stage sees labels, other items or whole documents.

## 4 · A real call
- Show the S6 request: system prompt from `context/task_item_understanding.md` plus the glossary; the user message holds only case number, type and title.
- The answer is JSON forced by a schema: queries in bokmål, nynorsk and English.
- S8: one segment between `<untrusted_document_content>` tags. The model returns `direct / decision` and a short note, and nothing else.
- Code then copies the text by ID and V1–V5 check it. For this item, 15 of 16 extracts passed and 1 was removed by V1.
- Everything runs on local Ollama. The cache key is a hash of model, messages and schema, which is why replay is deterministic.
- Files: `real_call_S6.json`, `real_call_S8.json`.

## 5 · Web UI 1
- Upload the møteinnkalling as PDF or Word. The importer reads the header and the saksliste.
- The Handling column has no default. The organiser must choose for every item, so a closed item can never slip through by accident.
- The meeting overview shows three columns per item: the agenda as read, how the system understood it, and the brief. The organiser can see why the system searched for what it did.
- Live demo option: open `.\make.ps1 ui` and show the same pages.

## 6 · Web UI 2
- Item review puts each extract beside a render of its page. The "Why this extract?" block shows the category, the matched search and the machine note, labelled as machine-written.
- Actions are remove, reorder, approve and reject, all logged by role and time, never by name.
- The shared meeting PDF is blocked until every item is reviewed and the organiser confirms the personal-data check. Our name screen cannot see names in running text, so a person has to.
- Techniques: FastAPI with server-side Jinja templates, PyMuPDF for page images and the PDF, SQLite for state, nb/nn/en.

## 7 · Safety harness in layers
- Read top to bottom: the coding agent while we build, then input, model, output, operations, release and evaluation.
- Every layer points to a test file or config that proves it, so it is more than a promise.
- Mention the kill switch: five measurable conditions, plus a `STOP` file or `BRIEFER_DISABLED=1`, checked between every stage and item.

## 8 · Layer 0 and the rules
- Our global `CLAUDE.md` applies to every project. The agent asks 5–10 questions, presents a plan with files, diffs and commands, and waits for an explicit "go". It also writes handoff notes and suggests rules for repeated corrections.
- `AGENTS.md` adds the project's hard rules, for example never touching `labels/` and never putting model text into extracts.
- Example: this deck went through that loop, and we changed the plan from 20 slides to 10.
- The table maps each course rule to its mechanism. Point out the honest gap: names in running text are not detected. The gitleaks hook is configured but not installed on this PC.

## 9 · Evaluation and stress tests
- Titles only went from 0.19 to 0.23 recall. Described dropped to 0.01.
- The drop is not a model problem. PS 93/26 ran out of its own budget, and that stopped four other items. Our own evaluation found this; it is an unintended bug, explained on the next slide.
- Live (0.05, 114 calls) and replay (0.01, 80 calls) disagree, and the next slide shows why.
- Stress tests cover two classes, each traced stage by stage and repaired. The repairs are verified by re-running the harness.

## 10 · Unintended bug, found by our own evaluation
- Cause, step 1: pointwise S8 sends the item description in every one of about 40 calls. With a description, a call costs about 1,500 tokens instead of 1,230, and PS 93/26 reaches 59,952 of its 60,000.
- Step 2: the error handler cannot tell a per-item overrun from a run overrun. It sets one run-wide flag, and every item that has not started yet is skipped (`pipeline.py:251` and `:173`).
- Step 3: two worker threads read that flag only when an item starts, so the result depends on timing.
- Walk through the timeline:
  - Live: model calls take seconds. PS 94/26 finished 2.1 s before the flag, so PS 95/26 started and produced 20 extracts.
  - Replay: calls take microseconds. PS 94/26 finished 0.15 s after the flag, so PS 95/26 was skipped.
- PS 93/26 and PS 94/26 are identical in both runs, so replay reproduces the model's answers but not the scheduling. That is a gap in our eval harness, and an honest result.
- Planned repair, not done yet: end only the item on a per-item overrun, keep the run stop for the run budget, add a unit test, make replay order-independent, and re-run both styles live and replay.

## 11 · Where we stand
- The harness is safe and reproducible, but recall is far below target. Retrieval is the bottleneck.
- Next steps:
  - fix the budget bug
  - bookmark scoping per item
  - a blind second annotator
  - dense multilingual retrieval
- If recall stays below 0.5 after two repairs, we keep retrieval and hand selection to a person. That is our abandonment criterion.
- Future work (blue panel):
  - The UI already logs every keep, remove, reorder, approve and reject per extract. Those are natural preference pairs, and with reinforcement learning from human feedback (for example DPO) or a reranker, the S8 judge can learn from every approved brief.
  - Guardrails: the IDs-only rule stays; gold labels never enter training; real-document review data needs a GDPR check; and we watch that it learns readers' needs, not one organiser's habits.
- Repo link, then questions.
