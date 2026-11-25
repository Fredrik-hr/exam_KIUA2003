# Handoff — Tutor feedback, separate upload, README Web UI (design branch) — 25.11.2026 00:16

Details: `docs/status.md` (task by task), `docs/results.md` (every number the report cites),
`README.md` (setup, commands, **Web UI** section), `docs/prompt_logs/` (one file per session).
`docs/section2_checklist.md` and `docs/report_checklist.md` are the user's personal checklists
for Compulsory 2: local only, never commit them (listed in `.git/info/exclude`, like
`report_draft.md`). Rules for the coding agent: `AGENTS.md`; the user's working rules
(questions → plan → approval, address the user by name): their global `CLAUDE.md`.

## Goal
The Agenda Brief Builder turns a council meeting agenda plus its case papers into reviewed
briefs of verbatim, checked extracts (Compulsory 2, KIUA2003). This session answered the
tutor's comment ("missed passages are not reviewable"), added a second upload position (agenda
and case papers as separate files), and documented the web UI in the README.

## Status
All work is on branch **`design`** and is **uncommitted** (21 files changed + 4 new, about
1 250 lines). `design` = `origin/design` = `0be585d`; `design` is 3 commits ahead of `main` and
has not been merged. **132 unit tests pass, `ruff` clean** (25.11.2026). Nothing is blocked.

## Done so far
- **Tutor feedback, S11 review pool.** New `src/briefer/review_pool.py`. The pipeline
  (`pipeline.py`) writes `runs/…/review_pool/<case>.json` (S7 hits that S8 left out, and
  coverage per section) plus `review_pool/docs/<doc_id>.json` (privacy-screened, indexable
  segments; about 7 MB per style for the real bundle). The item page gets *Det systemet ikke
  valgte*: other hits, BM25 search over the item's documents (not logged), coverage table,
  and *Legg til*. *Legg til* builds the extract by code, runs V1–V5 + V6, and refuses it on
  failure; additions are audited. `found_via: reviewer:(other_hit|search)` was added to
  `context/output_schema.json`. `assemble.why()` labels additions *lagt til av saksbehandler*
  in every output, including the meeting PDF. Files: `web/app.py`, `web/store.py` (`added`
  map), `item.html`, `i18n.py`. Tests: `test_review_pool.py`, `test_web.py`.
- **Eval: `missed_breakdown`** (`eval/harness.py`, `eval/summarize.py`). Each gold passage goes
  in one tier: selected → other hits → search only → unreachable. `docs/results.md`
  regenerated (additions only; the old numbers are unchanged). Real meeting: **71/83 gold
  passages reviewable** (selected 8 / 16, other hits 0 / 1, search only 63 / 54, unreachable 12,
  described / titles_only). All 12 unreachable passages are segments whose text is not
  verbatim on the page (a parser issue). Synthetic case: 47/47.
- **Report draft** (`report_draft.md`, local only): two blocks marked
  `% DRAFT – tutor response` (one sentence in Architecture; a "Making misses reviewable"
  paragraph after "What does not"), for the team to rewrite.
- **Separate upload position.** Front page: *Agenda og saksdokumenter hver for seg*
  (`POST /upload/separate`). The draft form gets a *Saksdokumenter* section with up to 20 PDFs.
  `step=attach` saves the files and suggests items with `agenda_import.suggest_items` (case
  number in the file name or the first 3 pages); `step=save` writes per-item attachments. The
  agenda file is not attached. Attachment titles are screened for names. The preview warns
  about processed items without files (warn, not block). The old one-file position is
  unchanged. Files: `agenda_import.py` (`DraftFile`, `per_item_attachments`,
  `to_agenda(..., per_item)`), `web/app.py`, `upload.html`, `index.html`, `i18n.py`,
  `AGENTS.md` (allowed writes). Smoke test: the real bundle split into the saksliste and 3
  files; 3/3 files matched from their page text.
- **README:** new `## Web UI` section (start commands, prerequisites, `.env` settings, pages
  in workflow order, enforced rules); every quoted UI label checked against `i18n.py`. Plus a
  dated reminder about two leftover smoke-test runs.
- `.gitignore` now ignores `comments.txt` (the tutor's comments, local only).
  `python-docx` was installed in `.venv` (`pip install -e .`).
- Prompt logs: `docs/prompt_logs/2026-11-24-tutor-feedback.md`,
  `docs/prompt_logs/2026-11-24-separate-attachments.md`.

## In progress
- Nothing half-done. The two pieces of work and the README update are finished and tested,
  but not committed.

## Next steps
1. Review the diff, then commit and push on `design` (the user's `gitcommitpush` skill). One
   or two commits: review pool + eval + docs, and separate upload + README.
2. Decide on the **old Word flow bug** (the user has been asked, no answer yet): the optional
   *Saksdokumenter (PDF)* field in `upload_draft_confirm` checks
   `isinstance(upload, fastapi.UploadFile)`, but `request.form()` returns Starlette
   `UploadFile`s, so the field is most likely never read. The fix is one line (use
   `StarletteUpload`, already imported in `web/app.py`) plus a test. Needs approval.
3. **Restore offline replay on `design`.** The committed `data/llm_cache/` has no S8 answers
   for the category prompt (from commit `03c4a2e`), so `make eval` in replay gives recall 0.00
   for the real meeting. Fix: run `.\make.ps1 eval-live` (Ollama: `llama3.2:3b`, `qwen2.5:7b`)
   and commit the new cache entries (scan them for names first). Until then, the report's
   "a grader can replay offline" holds on `main` only.
4. Merge `design` into `main` when the team is happy (the user's `release-to-main` skill
   targets `realagenda`; ask how they want `design` merged).
5. Report: rewrite the two `% DRAFT – tutor response` blocks; decide whether
   Table `tab:results` gets a "reviewable" column (0.86 / 0.86 real, 1.00 / 1.00 synthetic).
6. Delete the leftover smoke-test runs before a demo: `runs/20261124-200507-a49efa` and
   `eval/runs/20261124-200354` (README reminder; both gitignored).
7. Still open from before:
   - make the GitHub repo public before submission;
   - annotator B labels independently, then `label.py agree`, merge, overwrite the gold, and
     `eval-live` again (T30);
   - limit retrieval to each item's own bookmarks (S2/S7);
   - fix section paths mixing across items; this also explains why the coverage list shows no
     *denne saken* chips;
   - confirm the §3.4 targets with the lecturer;
   - later: T11 multilingual embeddings (ask before downloading a model), person-name NER,
     cross-block hyphenation (probably the cause of the 12 unreachable passages).
8. Deferred: `briefer purge` does not clean `data/raw/uploads/` (abandoned drafts leave PDFs
   there); the CLI `briefer convert` has no separate-files option (the team chose web UI
   only).

## Decisions and preferences
- The user's working rules: 5–10 clarifying questions with defaults, then a plan with files
  and diffs, then wait for "go". Start every reply with "Fredrik". "skip questions" and "just
  do it" are shortcuts.
- Tutor fix: code only, no model text, nothing written to `labels/`. Reviewer additions must
  pass V1–V5; searches are not logged; added extracts are labelled everywhere. Retrieval
  fixes stay a separate task.
- Separate upload: **separate upload positions** (the user rejected having PDF or Word pick
  the mode). One or more PDFs; code suggests items and the organiser confirms; a file can
  belong to several items or *Alle saker*; warn but allow items without files; max 20 PDFs;
  no Word attachments (V1–V5 need the PDF); web UI only.
- Real-meeting numbers use **provisional gold (annotator A only)**; always say so. The agent
  never drafts the B file and never uses labels when changing pipeline code.
- Always `python -m venv`, never conda. The synthetic case stays in the repo; only
  `algorithms.pdf` stays out. Meeting reports and prompt logs are part of the report.
- The agent suggested a `feature-wrapup` skill (tests, status row, README, prompt log); the
  user has not answered.

## Key files
- `src/briefer/review_pool.py`: S11 pool: build, load, search, reviewer extract.
- `src/briefer/web/app.py`: review UI; `_add_extract`, `_confirm_separate`, `/upload/separate`.
- `src/briefer/agenda_import.py`: møteinnkalling → draft; `suggest_items`, `DraftFile`.
- `src/briefer/web/templates/item.html`, `upload.html`, `index.html`: the new UI blocks.
- `eval/harness.py` (`missed_breakdown`), `eval/summarize.py` (reviewability table and
  backfill from old run logs).
- `docs/results.md`: regenerate with
  `python eval/summarize.py 20261024-045859 20261026-230539 20261028-232726 20261028-235709 --out docs/results.md`.
- `context/output_schema.json`: V6 schema (`found_via` pattern).
- `README.md` `## Web UI`: how to start and use the UI.

## Open questions / risks
- Offline replay is broken on `design` (see next step 3).
- The old Word *Saksdokumenter (PDF)* field is probably dead (see next step 2).
- Pool files add about 7 MB per run and style in `runs/`.
- Suggestions can be wrong when a case file mentions another case's number on its first
  pages; the organiser always confirms.
- An item with an attachment can still miss passages whose segment text is not verbatim on
  the page; V1 refuses them, and the reviewer cannot add them either.
- The real meeting PDF must keep SHA-256 `ecce772d…` for replay to hit the cache.

## How to verify
```powershell
git switch design
.\make.ps1 test        # 132 passed
.\make.ps1 lint        # All checks passed
.\make.ps1 ui          # http://127.0.0.1:8000
```
- Item page of run `20261124-200507-a49efa` (PS 93/26): *Det systemet ikke valgte* shows 40
  other hits; a search for "naturmangfold" gives 20 hits; *Legg til* on a search hit adds it
  with the *Lagt til av saksbehandler* chip.
- Front page: two upload positions. *Agenda og saksdokumenter hver for seg* → draft form →
  *Saksdokumenter* → *Last opp og foreslå saker* pre-ticks items.
- `docs/results.md`: each case has a "Where the gold passages are for the reviewer" table.
- `fylkesutvalget_2026-09-29.pdf` must be in the project root for runs and the eval.
