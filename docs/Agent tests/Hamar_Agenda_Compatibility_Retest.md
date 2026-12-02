# Compatibility retest of the revised Hamar agendas

Date: 26 November 2026  
Repository: https://github.com/Fredrik-hr/exam_KIUA2003.git  
Branch: `design`  
Tested commit: `0be585d7bf4971d733a5568e3f60fdd62ea03263`

## Result

All six revised agendas pass the document-compatibility checks. All 188 cases import
correctly from both PDF and Word, with exact titles, meeting body, municipality and start
date. The additional validation script reports **622 checks passed and zero failed**.
The program code is unchanged.

The normal CLI, native conversion functions and actual FastAPI upload, draft, confirmation
and preview handlers were exercised. These are handler tests using TestClient; no complete
browser interaction is claimed. Test confirmation choices were explicitly supplied for
these fictional agendas. Imported drafts still require organiser choices as designed.

| Agenda | Cases | Complete agenda pages | Case-paper pages | Revised case numbers |
|---|---:|---:|---:|---|
| Digital preparedness | 32 | 28 | 25 | PS 101/27 to PS 132/27 |
| Resident services | 32 | 28 | 25 | PS 201/27 to PS 232/27 |
| Welfare technology | 32 | 28 | 25 | PS 301/27 to PS 332/27 |
| School technology | 32 | 28 | 25 | PS 401/27 to PS 432/27 |
| Smart municipal buildings | 32 | 28 | 25 | PS 501/27 to PS 532/27 |
| KI in the council | 28 | 21 | 18 | PS 1/26 to PS 28/26 |

## Document corrections

- Case numbers now follow the supported `PS 101/27` format. Numbers are unique across
  the five 2027 scenarios, and all internal references were updated. The mapping is in
  `case_number_mapping.csv`.
- `Utvalg:` and `Dato:` appear explicitly at the front. Two-day meetings retain both
  dates in the notice; the YAML date is the first meeting day because the current schema
  has one date field.
- The complete case list occupies pages 2 and 3, within the importer's 15-page limit.
  Case numbers and titles are ordinary paragraphs, separated from the case papers.
- Each case-paper heading ends with its case number. A separate, clearly bounded
  proposed-decision block comes before the case presentation.
- Table content is retained as labelled text. Case-specific headings and metadata avoid
  ambiguous repeated text and the table-order section-reference defect.
- The case descriptions and proposed decisions are retained. Preservation of every case
  prose paragraph and the exact proposal text was checked after normalising whitespace
  and omitting printed page numbers at page breaks.
- The title for the KI pilot case uses a descriptive phrase to avoid the importer's false
  person-name flag for the product name. Agenda Brief Builder is still identified in the
  case text.
- The package includes six real case-paper PDFs and six validated YAML files referring
  to those PDFs. V01 and other V references remain an explicitly described plan for future
  supporting documents; separate V documents have not been invented or claimed as supplied.

## Detailed checks

| Check | Result |
|---|---|
| Native PDF import | 188 of 188 cases |
| Native Word import | 188 of 188 cases |
| CLI conversion | All 12 files exit successfully |
| Upload and draft pages | All 12 documents accepted; draft pages return HTTP 200 |
| Confirmed drafts | All 12 confirmations accepted; previews return HTTP 200 |
| Direct YAML upload and preview | All six accepted |
| Deterministic proposed-decision finder | Exact proposal recovered for all 188 cases in both PDF forms |
| Source verification V1 to V5 | Zero failures across 6,857 parsed segments in the 12 PDFs |
| Searchable text and printed page labels | All 304 pages across the two PDF forms |
| Title-based retrieval | Own case section found for all 170 substantive cases |
| Procedural gating | All 18 procedural cases excluded from processing by S0 |
| Configured personal-data screen | No flags or rejected PDFs |
| Existing unit tests | 103 passed and 2 skipped |
| Existing lint checks | Passed |

The 304 pages count the 161 complete-agenda pages and the 143 case-paper pages. The latter
are copies of the corresponding pages from the complete agendas, so these are not 304
independent source pages. All 161 complete-agenda page images were reviewed; all 143
case-paper pages were also checked to render identically to their matching agenda pages.
The section verification diagnostic includes heading and body segments. Its success is
not a measured precision or recall score.

## Limits and remaining application issue

Fresh model-generation tests were attempted, but could not start because a model download
was blocked by the workspace network restriction. **No fresh model inference completed
in this retest.** These results establish input, retrieval and source-reference compatibility;
they do not establish the quality of a newly generated full meeting brief.

The two skipped unit tests depend on a missing external meeting PDF. These input corrections
also do not repair the previously reported application defect that can approve a halted brief
after rejecting it. No application source code was changed, and that review transition was
not retested with new model output here.

## Reproduce

Extract the package into the root of the repository on the `design` branch. The fixture
PDFs live under `tests/cases/`, which the repository permits in Git. Nothing is automatically
placed in the watched inbox. After the normal repository setup, run:

```bash
.venv/bin/python docs/testing/hamar_agendas/validate_agendas.py --repo . --expected docs/testing/hamar_agendas/expected_agendas.json --out docs/testing/hamar_agendas/compatibility_results.json
make test
make lint
```

On Windows, use `.venv\Scripts\python.exe` and the repository's PowerShell commands.
The validator writes normal test uploads to `data/raw/uploads/`, pending agendas to
`inbox/pending/`, and CLI drafts to `data/derived/agenda_drafts/`. It does not start model
generation or approve a generated brief.

For an actual model run with Ollama available, run one supplied agenda, for example:

```bash
.venv/bin/python -m briefer run tests/cases/hamar_agendas/hamar_digital_beredskap_2027/agenda.yaml
```

Use `record` or `live` mode for new generation; a replay cache from the old files does not
cover the revised document hashes. Review the resulting run status before treating it as
a completed brief. Full machine-readable checks, source hashes, dependency versions and
baseline test logs are included beside this report.
