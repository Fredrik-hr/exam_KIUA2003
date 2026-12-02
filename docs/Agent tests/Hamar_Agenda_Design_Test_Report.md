# Hamar agenda tests on the design branch

Tested repository: https://github.com/Fredrik-hr/exam_KIUA2003.git  
Branch: `design`  
Commit: `0be585d7bf4971d733a5568e3f60fdd62ea03263`  
Report generated: 25 November 2026, 23:29 CET

## Result

The six agendas currently fail the normal PDF and Word import workflow. All 12 files produce
zero recognised agenda items. This includes the five new 21-page agendas and the original
13-page KI agenda. The files contain 188 cases in total; the importer does not recognise their
case-number format.

The repository's existing unit suite passes: **103 passed, 2 skipped**. Ruff also passes.
The extra compatibility checks supplied with this report produce **24 failed, 12 passed**.
These additional failures reproduce input-format, section-reference and proposed-decision
problems that the existing unit suite does not cover.

An additional isolated review-transition test fails: rejecting a halted brief makes it
approvable, and the application then allows PDF export. This bypass is independent of the
agenda import failure.

A local Ollama server was installed and both configured models were downloaded. Six live
smoke runs were completed after explicitly adapting the inputs to YAML: one substantive case
and the three procedural cases from each agenda. Substantive-case statuses were
4 awaiting review and 2 halted. These are subset tests, not six complete live meeting runs.

No tracked repository files were changed. All source documents were retained unchanged.

## Inputs and native upload results

| Agenda | PDF pages | Expected cases | PDF imported | Word imported | Adapted YAML preview HTTP |
|---|---|---|---|---|---|
| Digital preparedness | 21 | 32 | 0/32 | 0/32 | 200 |
| Resident services | 21 | 32 | 0/32 | 0/32 | 200 |
| Welfare technology | 21 | 32 | 0/32 | 0/32 | 200 |
| School technology | 21 | 32 | 0/32 | 0/32 | 200 |
| Smart municipal buildings | 21 | 32 | 0/32 | 0/32 | 200 |
| Original KI agenda | 13 | 28 | 0/28 | 0/28 | 200 |

Each PDF and Word file was tested through all of the following:

1. `agenda_import.convert` directly;
2. the real CLI command `python -m briefer convert FILE`;
3. the actual FastAPI upload and draft-page handlers using `TestClient`.

The CLI exits with code 2. The upload itself redirects with HTTP 303, but opening the draft
returns HTTP 400. The reported error is:

```text
no agenda items found (expected lines such as 'PS 12/26 Title')
```

The importer recognises `PS`, `RS`, `OS`, `DS` and `FO` followed by a space and a number.
The supplied documents use `DB-01/2027`, `DI-01/2027`, `VT-01/2027`, `SK-01/2027`,
`SB-01/2027` and `TEST-01/2026`. Their timetable tables also place the case-series label
separately from the numeric case column.

The date parser recognises labels such as `Dato:` and `Møtedato:`. It does not recognise
`Foreslått møtetid:` in the five new documents; the original document also lacks the exact
header punctuation it expects. All six imported draft dates are blank.

An additional diagnostic changed the case-prefix text in memory only. With the normal
15-page import limit, it recognised just **24 of 32** case headings in each long PDF.
Reading all pages recovered 32, but titles incorrectly included case-body text, reaching
more than 1,500 characters. Prefix support alone is therefore insufficient: the importer
also needs to distinguish the saksliste from the following case papers.

## Adapted YAML and source-document checks

To isolate downstream behaviour, separate YAML inputs were prepared from the current PDF
and Word contents. Original case numbers, full Word headings, descriptions and proposed
decisions were retained. Attachment titles use the Word document heading, because PDF text
reading order may place a footer first. Every `closed` and `in_scope` value was set explicitly. Each
agenda's first two cases and closing case were classified as procedural. The agendas are
marked synthetic because their dates, proposals and budgets are fictional.

All six YAML inputs validate and load in the application's preview. They contain **170
processable cases and 18 procedural cases**. No pipeline defaults were introduced, and
procedural gating was retained.

The bundle also includes six portable YAML copies pointing to the adjacent `agendas`
folder. All six source links were checked against the tested PDF hashes. The resident-services
smoke case was successfully replayed with these relative links, retaining its reviewable status.

All **118 PDF pages** have searchable text. The configured privacy screen rejected none
of the six documents and flagged no personal-data segments. This reports the configured
rule-based screen; it is not a general guarantee about personal-data detection.

| Agenda | Indexed segments | V4 failures | Own case found by title search | Decision finder succeeds |
|---|---|---|---|---|
| Digital preparedness | 301 | 49 | 29/29 | 0/29 |
| Resident services | 302 | 50 | 29/29 | 0/29 |
| Welfare technology | 302 | 50 | 29/29 | 0/29 |
| School technology | 302 | 51 | 29/29 | 0/29 |
| Smart municipal buildings | 302 | 50 | 29/29 | 0/29 |
| Original KI agenda | 205 | 1 | 25/25 | 0/25 |

Searching with each case title retrieves its own case section for **170/170** processable
cases. Each case's proposed-decision paragraph is also present among those candidates.
This measures source-section and proposal availability in S7, not relevance precision or
recall over all potentially relevant passages.

For the source-reference diagnostic, code assembled every indexed segment as a potential
extract and ran the real verification functions. Of **1714** potential extracts,
**251** failed V4, the section-reference check. V1, V2, V3 and V5 did not fail in
this diagnostic. Printed page labels were not detected on any of the 118 pages; V3 passes
because both the parser and verifier agree on an absent label. Physical page references
are available.

Most V4 failures concern the timetable and budget tables. The parser appends table rows
after ordinary text blocks, assigning rows to a later heading although their physical
position is above it. A smaller number concern repeated paragraph text: verification uses
the first text match on a page, which can belong to the preceding case. These are genuine
section mismatches; they are not fabricated quotations. The verifier rejects such extracts
when they are selected.

The deterministic proposed-decision finder returns no decision blocks for **170/170**
processable cases. It expects a header segment ending in the case number. These documents
put the case number before the title. The LLM can still select the decision paragraph from
S7 candidates, but the promised code-based decision guarantee does not work for this layout.

## Live model smoke tests

Server: Ollama `0.40.18`. S6 uses `llama3.2:3b`; S8 uses `qwen2.5:7b`, pointwise strategy.
The branch's temperature, seed, 12,288-token context and token budgets were retained.
The server ran on CPU with approximately 10 GB RAM, one loaded model and one inference
request at a time. Model names and digests are recorded in `results/ollama_models.json`.
The source PDFs had already been parsed during component checks, so these are warm-document
timings. Installation and model-download time are excluded.

Each smoke input includes case 06 and the three procedural cases. The complete source PDF
remains available to retrieval. No mock model answers or manually fabricated cache entries
were used. `record` mode saved the actual responses for replay.

| Agenda | Live case | Final status | S7 candidates | LLM calls | Tokens | Extracts checked | Removed | Seconds |
|---|---|---|---|---|---|---|---|---|
| Digital preparedness | DB-06/2027 | halted | 29 | 30 | 48123 | 9 | 2 | 323.2 |
| Resident services | DI-06/2027 | awaiting_review | 28 | 29 | 46431 | 12 | 1 | 295.6 |
| Welfare technology | VT-06/2027 | awaiting_review | 32 | 33 | 52260 | 15 | 1 | 329.0 |
| School technology | SK-06/2027 | awaiting_review | 34 | 35 | 54839 | 11 | 2 | 314.5 |
| Smart municipal buildings | SB-06/2027 | halted | 30 | 31 | 48874 | 14 | 4 | 286.9 |
| Original KI agenda | TEST-06/2026 | awaiting_review | 24 | 25 | 38234 | 12 | 0 | 261.7 |

The raw run summaries, stage logs and JSON/Markdown/HTML briefs are included. A status of
`draft_incomplete`, `halted` or `nothing_found` is not a successful completed brief. Read
the associated `skip_reason` and stage log before interpreting an empty result.

Recorded reasons for incomplete or halted smoke cases:

- `DB-06/2027`: kill switch condition 1: 2 of 9 extracts failed V1-V5 (> 20%)
- `SB-06/2027`: kill switch condition 1: 4 of 14 extracts failed V1-V5 (> 20%)

The actual live review pages, item pages and orientation pages were also exercised through
the application handlers. All returned HTTP 200. Unreviewed meeting exports returned HTTP
409. All 2 direct approval attempts on newly halted items returned HTTP 400, as intended. These checks used
the real live outputs. The normal live smoke review states were left unapproved.

A separate review database was used to test the positive export path with `DI-06/2027`.
After inspecting the source passages, the organiser review kept its background, assessment
and proposed resolution, and removed eight metadata or broader-context extracts. Approval
redirected successfully. Export without the personal-data confirmation returned HTTP 400;
the confirmed test export returned HTTP 200 and produced a **3-page
PDF**. All three retained passages are present verbatim in its text. Editing the organiser
note after approval returned the review to an unapproved state and blocked export with
HTTP 409. The PDF is explicitly marked as a test of one case, not a complete meeting brief.
Its source links refer to local test files.
The sample also contains a machine-written Norwegian note with the misspelling
"sammenwerkes". Source-verification checks do not validate the grammar of model-written notes.

A qualitative category check found **2** kept timing rows labelled as `decision`. A meeting time is not a proposed resolution. This is a model classification error that verbatim-source checks cannot catch. It is separate from quotation integrity and is recorded in `results/live_ui_corrected_results.json`; it is not a precision estimate.

## Halted-review transition defect

Using the real halted `DB-06/2027` output and a separate test database, the following
transition was reproduced:

| Action | HTTP result |
|---|---|
| Approve the original halted brief directly | 400 |
| Reject the halted brief | 303 |
| Approve the same brief after rejecting it | 303 |
| Export the resulting meeting PDF | 200 |

The last response is a PDF even though the underlying pipeline status remains `halted`.
The response was inspected locally as test data and was not sent to participants. The
isolated review was left rejected afterwards. `test_halted_review_guard.py` reproduces the
failed expectation, and `results/halted_transition_results.json` records the full result.

The approval handler checks the mutable review status, which becomes `rejected`, instead
of enforcing the original brief's halted status. Approval and export checks should consult
the immutable pipeline status as well. Rejecting a failed item can remain a valid way to
exclude it; rejection must not unlock approval of that same halted output.

## Full-meeting replay checks and repository baseline

After the live tests, all six completed smoke inputs were replayed from the actual saved
model responses. Statuses, extracts, verification results, model-call counts and token
accounting matched the live outputs exactly. The replay runs took
0.1
seconds per smoke input. This confirms reproduction from recordings, not independent
agreement between fresh model runs.

Before live model responses were generated, all six complete YAML meetings were run in
both `described` and `titles_only` styles: 12 pipeline runs, 376 item outputs. Counts were
36 skipped and 340 incomplete.
The 340 substantive outputs are incomplete because the repository
has no recorded S6 responses for these new inputs. The 36 procedural outputs are correctly
skipped with no model calls. This demonstrates cache coverage limits, not measured live
relevance quality.

The canonical repository baseline was run with the committed fixture PDFs restored:

- Existing unit suite: 103 passed; two real-document checks skipped because
  `fylkesutvalget_2026-09-29.pdf` is absent.
- `make lint`: passed.
- `make eval`: completed the available `edge_documents` case in both styles. Its positive
  case remained `draft_incomplete` because of an S8 replay-cache miss; reported recall is
  zero. It is not a clean positive-quality result. The three rejection cases and one
  skipped case were correct in each style.
- The textbook and real county-meeting evaluation cases were not run because their
  source PDFs are missing. The command's successful exit must not be read as full
  evaluation coverage.

The initial `make synthetic` invocation regenerated two tracked fixture PDFs. Those two
files were restored from the tested commit before recording this canonical baseline.
No tracked source or fixture differences remain.

## Scope and limits

The agenda PDFs themselves are the only supplied case-paper attachments. Their V01-V10
references describe proposed documents; those documents do not exist in the supplied
material. The original KI agenda similarly proposes V01-V08. Retrieval across those
separate large documents, tables and cross-references cannot be evaluated from this input.
No precision or recall score is claimed for the Hamar agendas because a manually labelled
relevance set was not supplied. The live runs cover one substantive case per agenda.

The HTTP checks exercise real application handlers and templates. They are not a claim
that every interactive browser action was manually inspected. Test briefs were not sent
to meeting participants or published.

## Recommended fixes

1. **Review transition:** enforce the original pipeline status when approving or exporting
   an approved brief; cover the halted -> rejected -> approved transition in a regression
   test. A rejected halted item may be excluded from the meeting export without approving it.
2. **Import:** support these case-number forms, read timetable columns as a structured
   saksliste, separate titles from body text, recognise the meeting-date labels and
   account for the two-day meetings. A blind prefix-regex change is insufficient.
3. **Section references:** preserve source positions for table rows and repeated text,
   then use those positions during V4 verification instead of relying on sequence order
   and the first string match.
4. **Proposed decisions:** recognise case headings with a title after the number, and
   stop the decision block before the next case or document-reference paragraph.
5. **Reproducibility:** refresh legitimate replay recordings after parser or prompt
   changes, and make incomplete positive evaluation cases prominent in the result.
6. **Evaluation data:** supply the planned attachment PDFs and independently label
   relevant passages before reporting end-to-end retrieval accuracy.

## Reproducing the checks

Extract the result package into a folder and clone the repository as its `repo` subfolder:

```bash
git clone --branch design https://github.com/Fredrik-hr/exam_KIUA2003.git repo
cd repo
git checkout 0be585d7bf4971d733a5568e3f60fdd62ea03263
make setup
make test
make lint
```

Return to the extracted package folder. Its `agendas` directory contains the tested source
files, and the scripts regenerate local paths for the current machine:

```bash
repo/.venv/bin/python run_import_checks.py
repo/.venv/bin/python run_pipeline_checks.py prepare
repo/.venv/bin/python run_pipeline_checks.py components
repo/.venv/bin/python run_pipeline_checks.py pipeline --mode replay
repo/.venv/bin/python -m pytest -q test_hamar_compatibility.py
```

The compatibility suite is expected to fail on this commit: those failing assertions are
the reproduced defects. On Windows, use `repo\.venv\Scripts\python.exe` for the Python
commands and the repository's PowerShell setup commands from its README.

For the same live smoke cases, start Ollama on the machine running the program and pull
`llama3.2:3b` and `qwen2.5:7b`, then run:

```bash
repo/.venv/bin/python run_live_smokes.py
```

The optional `setup_ollama_linux.py` installs the tested Linux x86_64 CPU runtime into a
private `ollama` folder. `live_session.py` then owns the server, model downloads and live
test child in one process environment and stops the server afterwards. It also prevents
the workspace's external download proxy from interfering with local app requests.
The software and model weights themselves are not bundled in the result package.

For complete live meeting runs after reviewing the prepared YAML files, use
`run_pipeline_checks.py pipeline --mode record`. That command runs both styles and can
take substantially longer than the smoke tests. It remains subject to the branch's
token budgets and verification gates.

After at least one halted smoke case is present, run
`repo/.venv/bin/python -m pytest -q test_halted_review_guard.py` for the separate transition
regression. Its single test is expected to fail on the tested commit.

## Included evidence

- `results/import_results.json`: hashes and native import/CLI/HTTP results for all 12 files.
- `results/baseline_eval_summary.json`: committed-fixture evaluation coverage and incomplete-case reasons.
- `results/import_diagnostics.json`: prefix-only and 15-page-limit diagnostic.
- `results/component_results_corrected.json`: source verification failures and per-case retrieval counts.
- `results/proposal_candidate_checks.json`: availability of the proposal paragraph in S7.
- `results/compatibility_junit.xml`: machine-readable additional test failures.
- `results/pipeline_corrected_replay_results.json`: 12 complete-meeting replay attempts.
- `results/live_replay_results.json`: the six completed smoke outputs reproduced from recordings.
- `results/portable_replay_results.json`: source hashes and a replay using relative source links.
- `results/live_smoke_corrected_results.json`, live stage logs and briefs: actual model results.
- `results/live_ui_corrected_results.json`: review-page responses, export gates and category examples.
- `results/reviewed_export_corrected_results.json` and the marked test PDF: isolated review/export check.
- `results/halted_transition_results.json`: the halted -> reject -> approve export bypass.
- `results/ollama_models.json`: server version and downloaded model digests.
- `results/requirements_test_environment.txt`: the dependency versions used for the checks.
- Reproduction scripts, adapted YAML inputs, original agendas and test logs.
