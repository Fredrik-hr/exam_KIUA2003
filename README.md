# Agenda Brief Builder

KIUA-2003, autumn 2026. For each item on a meeting agenda, the workflow searches the public
PDF attachments and collects every relevant passage **verbatim**, with physical page, printed
page label, section path and a `#page=N` link. The organiser reviews and approves each brief
in a local web UI. A brief is a **supplement to the full documents, never a replacement**.

Design rule: **the LLM selects segment IDs; code copies and checks the text** (V1–V7, §3.2 of
`project_plan.md`).

## Exam submission

The white paper describes the commit tagged **`exam`** on branch `exam-submission`.

- White paper source: `report/whitepaper.tex` (single file, NeurIPS preprint style embedded).
- Evaluation run in the paper's Appendix B: `20261202-144803`; numbers-only summary in
  `docs/results.md` (`eval/runs/` itself is not committed, because its reports quote the
  source documents).
- Stress tests, failures and repairs: `docs/stress_tests.md`. Coding-agent sessions:
  `docs/prompt_logs/`.
- Reproduce the normal run and the evaluation run with the steps below.

## Reproduce from a fresh clone

Requirements: Python 3.11+ (a plain `python -m venv`; if `python` is not on PATH, use the
full path to `python.exe`, or set `$env:PYTHON` before `.\make.ps1 setup`).
[Ollama](https://ollama.com) is only needed for live runs; `make eval` replays offline.

```powershell
# Windows (PowerShell)
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
ollama pull llama3.2:3b; ollama pull qwen2.5:7b
.\make.ps1 synthetic          # generate the synthetic edge-case PDFs
.\make.ps1 test               # unit tests (no model needed)
```

```bash
# Linux / macOS
make setup && ollama pull llama3.2:3b && ollama pull qwen2.5:7b
make synthetic && make test
```

Test document: put `algorithms.pdf` (Dasgupta, Papadimitriou, Vazirani, *Algorithms*, 2006
draft; not committed) in the project root.

Real meeting (`tests/cases/fylkesutvalget_2026-09-29/`): Fylkesutvalget, Innlandet
fylkeskommune, 29.09.2026. Download the møteinnkalling (one 1 319-page PDF with case papers
and all attachments) from
<https://prod01.elementscloud.no/publikum/920717152/DmbMeeting/1544> and save it as
`fylkesutvalget_2026-09-29.pdf` in the project root (not committed).

### A normal run

```powershell
.\make.ps1 run                                   # = python -m briefer run tests/cases/fylkesutvalget_2026-09-29/agenda.yaml
.\make.ps1 ui                                    # http://127.0.0.1:8000 — see "Web UI" below
```

The default run is the real Fylkesutvalget meeting (6 items, one 1 319-page bundle) and needs
`fylkesutvalget_2026-09-29.pdf` in the project root. A cold first run (live models, about 230
LLM calls) takes about 6 minutes on a Ryzen 7 7700 / 32 GB / RTX 4070 SUPER; a repeat run that
hits the cache in `data/llm_cache/` finishes in seconds.
The synthetic textbook agenda is still available (needs `algorithms.pdf` and `make synthetic`):

```powershell
.\make.ps1 run -Agenda tests/cases/algorithms_synthetic/agenda.yaml   # Linux/macOS: make run AGENDA=…
```

From a møteinnkalling (PDF or Word) without the web UI:

- **CLI:** `python -m briefer convert innkalling.pdf` writes a draft to
  `data/derived/agenda_drafts/`; fill in every `closed` / `in_scope` and move it into `inbox/`.

Unattended: drop an `agenda.yaml` into `inbox/` and run `python -m briefer watch` (or
`watch --once` from Task Scheduler / cron every 5 minutes). Runs stop at *awaiting review*;
nothing is shared without approval.

Briefs are written to `runs/<run_id>/<meeting>/<style>/` as JSON, Markdown and HTML, with
`run_log.jsonl` (every stage, every item) and `run.json` (summary, tokens, timing).

Every extract records **why** it is there: a need-to-know category chosen by S8 (*Hva skal
vedtas*, *Hva saken gjelder*, *Konsekvenser*, *Vurdering*, *Innspill*, *Annet relevant*), the
search phrase that found it, and the model's one-line note. The proposed decision
(innstilling) is found by code (S7b, `innstilling.py`), never by the model. How this is shown
in the review UI: see [Web UI](#web-ui).

### An evaluation run

```powershell
.\make.ps1 eval          # replay recorded LLM answers: deterministic, offline, free
.\make.ps1 eval-live     # call the configured models and refresh the replay cache
.\make.ps1 eval -Case algorithms_synthetic
```

Every case runs twice (as described, and titles only). Output: `eval/runs/<timestamp>/`
with `results.json`, `report.md` and the raw run logs.

**From a fresh clone (no Ollama needed).** The recorded model answers are committed in
`data/llm_cache/`, so replay is offline. Download the real meeting PDF (see above) and run
`.\make.ps1 eval -Case fylkesutvalget_2026-09-29` (Linux/macOS: `make eval CASE=…`). The
cache only matches the exact file the answers were recorded from:
SHA-256 `ecce772de86349ddaef2049400cac65cd8b776470386a4f0553792f881aa3ba5`. A case whose
source PDF is missing (e.g. `algorithms.pdf`) is reported as "not run" instead of failing.
Real-meeting numbers use provisional gold (annotator A only); see `docs/labelling_guideline.md`.

## Web UI

The review UI is a small local web app (FastAPI; one organiser, no user accounts). It runs on
your own machine, and nothing is shared until an organiser approves and exports.

### Start it

```powershell
.\make.ps1 ui                                       # Windows
make ui                                             # Linux / macOS
python -m briefer ui --host 127.0.0.1 --port 8000   # directly; both options are optional
```

Open <http://127.0.0.1:8000>. Stop it with Ctrl+C.

Before you start:

- The venv is set up (`.\make.ps1 setup` / `make setup`, see above).
- The front page lists the runs in `runs/`. With none it is empty: do `.\make.ps1 run` first,
  or upload an agenda from the UI.
- Starting a run from an upload calls the models configured in `config/llm.yaml`, so Ollama
  must be running with those models pulled. Reviewing existing runs needs no model.

Settings (in `.env`; see `.env.example`):

- `BRIEFER_UI_PASSPHRASE`: when set, every page asks for this passphrase first (`/login`).
- `BRIEFER_UI_LANG`: default UI language, `nb` (default), `nn` or `en`. The *NB / NN / EN*
  links in the header switch it for your browser.

### What you can do, in workflow order

**1. Upload an agenda** (front page, right-hand panel). There are two upload positions:

- *Last opp agenda*: an `agenda.yaml` (max 200 KB; *Last ned eksempelagenda* gives a template), **or**
  one møteinnkalling (`.pdf`/`.docx`) that holds the agenda and the case papers in one file.
  For the møteinnkalling, the UI reads the meeting header and the saksliste and shows a form:
  choose a *Behandling* for every item (*Behandles*, *Lukket sak*, *Utenfor omfang* or
  *Utelat*; there is no default) and fix any title flagged for a name. For a Word agenda, the
  form has a field for the case-paper PDF. *Lagre og kontroller* leads to the preview.
- *Agenda og saksdokumenter hver for seg*: choose the agenda alone (`.pdf`/`.docx`). The same
  form then has a *Saksdokumenter* section: upload one or more PDFs (max 20) with *Last opp og
  foreslå saker*. Code suggests the item(s) for each file from the case number in its file
  name or on its first pages. Tick or untick per file (*Alle saker* for shared attachments),
  rename a title that holds a name, then *Lagre og kontroller*. The agenda file itself is not
  an attachment here.

The preview (*Agendaen er gyldig*) shows the meeting, every item with its attachments and
whether it will be processed or skipped, and a warning for items to be processed that have no
attachment (they still run, and end as *ingen funn*). Nothing runs until *Start kjøring*; the
run then appears on the front page when it finishes.

**2. Møter** (front page): every run with meeting, date, municipality, run ID, agenda style
and brief language, and counts of items, approved items, extracts and pages, with a progress
bar of approved items.

**3. The meeting page** (click a run): the run's LLM calls, tokens and time; counters for
items, awaiting review, approved, and extracts that passed the source checks; the agenda file
(*Vis agendafilen* shows it raw) and the attached documents. Each item is one row in three
columns: *Agenda (innlest)* (case number, type, open/closed, in scope, title, description),
*Tolkning* (the model's topic and the search phrases it ran), and *Brief (resultat)* (status,
number of extracts, verification summary, *Gjennomgå*). Buttons: *Orientering*,
*Del som PDF* and *Start gjennomgang*.

**4. The item page** (*Gjennomgå*), where the review happens:

- *Slik systemet forstod saken*: the topic and the search phrases.
- The extracts, verbatim, each next to a picture of its PDF page, with page, printed page
  label, section and a link to that page in the PDF. *Hvorfor dette utdraget?* gives the
  category (*Hva skal vedtas*, *Hva saken gjelder*, *Konsekvenser*, *Vurdering*, *Innspill*,
  *Annet relevant*), the search phrase that found it with the matched words marked, and the
  model's note, labelled as machine-written. The proposed decision (innstilling) is found by
  code, not by the model.
- Edit the brief: move extracts up or down, *Fjern* / *Gjenopprett*, write a *Merknad fra
  møtesekretariatet*, and choose *Språk i brief* (nb/nn/en for labels and disclaimer; the
  extracts always stay in the source language).
- *Det systemet ikke valgte*: passages the pipeline did not select can still be reviewed.
  *Andre treff som ikke ble valgt* lists the retrieval hits that were left out. *Søk i sakens
  dokumenter* is a keyword search (BM25, no model, not logged) over the item's own documents,
  never over text flagged for personal data. *Dekning per seksjon* shows which sections had
  no hits. *Legg til* copies the passage from the source by code and runs V1–V5 on it; a
  passage that fails is refused with the reason. Added extracts are marked *lagt til av
  saksbehandler* everywhere they appear. Runs made before this feature say "Kjør saken på
  nytt".
- *Godkjenn brief* or *Avvis*. Any change after approval sends the item back for review. An
  approved item can be exported on its own as HTML, Markdown or JSON.
- *Logg*: every action on the item, with time and role.

**5. Orientering** (meeting page): per item, 1–2 short verbatim extracts per category,
decision first, as reviewed, for getting oriented before the meeting. Printable.

**6. Del som PDF** (meeting page): one PDF for the participants, with a front page listing
every item and page numbers, the orientation per approved item, and all extracts as an
appendix. You can add a note for the meeting and choose the PDF language. It is enabled only
when every processed item is approved or rejected, and only after you tick that the extracts
were checked for personal data (logged). Rejected items say *ingen brief*; closed items show
the case number and *lukket sak* only, never the title.

**Slik fungerer det** (header): a plain-language explanation of how the briefs are made.

### Rules the UI enforces

- Only approved briefs can be exported. The meeting PDF needs every processed item approved
  or rejected, plus the personal-data confirmation.
- Closed items are never processed, and their titles never appear in an export.
- Extract text is never typed in or written by a model: it is copied from the source by
  segment ID, and anything the organiser adds must pass V1–V5.
- Uploaded files are saved read-only to `data/raw/uploads/`. Agendas go to `inbox/pending/`
  and reach `inbox/` only on *Start kjøring*.
- Every review action, export and refused addition is logged in `briefer.sqlite` by role,
  never by name. Searches are not logged.

## Configuration

| File | What |
|---|---|
| `config/llm.yaml` | provider + model per stage (S6, S8, judge), S8 strategy (`agent` / `pointwise`), `gdpr_approved` per provider |
| `config/budget.yaml` | token caps per item / run, currency cap |
| `config/sources.yaml` | fetch allowlist |
| `config/killswitch.yaml` | kill-switch thresholds |
| `.env` (from `.env.example`) | API keys, `BRIEFER_LLM_MODE`, `BRIEFER_DISABLED`, UI passphrase |

Stop everything: create a file named `STOP` in the project root, or set `BRIEFER_DISABLED=1`.

## Repository

```
config/      provider, budget, allowlist, kill switch, privacy
context/     prompts, rubric, glossary, injection policy, output schema, brief style
src/briefer/ agenda (S0) fetch (S1) parse (S2) privacy (S3) index (S4) xref (S5)
             understand (S6) retrieve (S7) agent (S8) assemble (S9) verify (S10) web (S11)
             llm/ (interface, adapters, cache, budget) safety (kill switch) pipeline cli
labels/      gold labels — never read by the pipeline
tests/       unit tests; cases/ (agendas + synthetic PDFs + rejected input)
eval/        harness, metrics, labelling helper, judge, runs/
docs/        labelling guideline, stress tests, meeting reports, prompt logs
```

## Licences and data

PyMuPDF is AGPL-3.0; this repository is public course work. `algorithms.pdf` is a copyrighted
textbook used only locally as a test document and is not committed. All other test PDFs are
synthetic and generated by `tests/cases/make_synthetic.py`.

## Status

See `docs/status.md` for what is built, what is measured, and what is still open.

**Reminder (24.11.2026):** two smoke-test runs from the S11 review-pool work are still on
disk and can be deleted before a demo: `runs/20261124-200507-a49efa` (shows in the review UI
with incomplete items, since replay had no S8 answers) and `eval/runs/20261124-200354`. Both
folders are gitignored.
