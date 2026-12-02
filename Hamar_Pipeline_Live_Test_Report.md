# Live pipeline test of the revised Hamar agendas

Test date: 26 November 2026  
Repository: https://github.com/Fredrik-hr/exam_KIUA2003.git  
Branch: `design`  
Commit: `0be585d7bf4971d733a5568e3f60fdd62ea03263`

## Result and scope

The live pipeline completed for one substantive case from each of the six revised agendas.
All six reached `awaiting_review`. The three procedural cases included with each agenda
were correctly skipped: 18 skips in total. Every run used the full matching case-paper PDF.
This is six live subset runs, not six complete live meeting runs covering all 188 cases.

The previous model-download restriction was resolved on this attempt. Ollama 0.40.18 ran
locally on CPU, using the branch's configured `llama3.2:3b` for S6 and `qwen2.5:7b` for S8.
Prompts, seed, temperature, context size, token budgets and verification rules were unchanged.
Model digests are in `ollama_models.json`. No fabricated model answers were used.

| Agenda | Live case | Status | Extracts checked | Failed extracts | Model calls | Seconds |
|---|---|---|---:|---:|---:|---:|
| Digital preparedness | PS 106/27 | awaiting_review | 11 | 0 | 19 | 225.3 |
| Resident services | PS 206/27 | awaiting_review | 16 | 0 | 20 | 244.6 |
| Welfare technology | PS 306/27 | awaiting_review | 12 | 0 | 28 | 290.6 |
| School technology | PS 406/27 | awaiting_review | 12 | 0 | 26 | 265.0 |
| Smart buildings | PS 506/27 | awaiting_review | 12 | 0 | 27 | 282.0 |
| KI in the council | PS 6/26 | awaiting_review | 20 | 0 | 27 | 267.2 |

Total: **147 actual model calls**, **219,592 accounted tokens**, and approximately
**26.2 minutes** for the six live runs. Source PDFs were already parsed, so
these timings exclude document-cache warm-up, installation and model downloads.

## Verification and review checks

- All 83 selected source extracts passed V1 to V5, and all six brief schemas passed V6.
  No source extracts were removed and no run halted or exceeded its token budget.
- In resident services, one machine-written note introduced `206` and `27`, which were
  absent from its extract. V2 removed that note while retaining the valid quotation.
  This is recorded in `live_results.json`; it must not be described as zero note errors.
- The proposed-decision block is present in each substantive brief.
- Meeting, item and participant-orientation handlers returned HTTP 200 for all six runs.
- Unreviewed meeting PDF exports returned HTTP 409 for all six runs, as intended.
- Replaying the six subset runs from the actual saved model responses reproduced their
  statuses, extracts, verification results and token accounting exactly. Replay establishes
  reproducibility from recordings, not independent agreement across fresh model runs.

Review checks used the actual application handlers through TestClient and an isolated
review database. They are not a claim of manual browser testing. No brief was approved,
published or sent to meeting participants, and no new participant export PDF is claimed.

## Output quality issue

The original KI brief still contains clear category mistakes: its meeting-time and
meeting-date metadata are labelled `decision`. Two concrete examples are retained in
`classification_examples.json`. Several attachment-reference and descriptive passages also
appear in that category. These source quotations are genuine, but their categorisation
needs correction by the reviewer. Source-integrity checks cannot establish relevance or
category correctness. No manually labelled relevance set was supplied, so no precision or
recall estimate is reported.

The pipeline therefore works through generation and verification on these tested cases;
the output still needs organiser review. The previously reported halted-review approval
bypass is an application-code defect and was not repaired or retested by these successful
normal-path runs.

## Complete-meeting replay diagnostic

Before new recordings existed, all six complete agendas were run in both `described` and
`titles_only` modes. The 12 runs produced 376 item outputs: 36 correct procedural skips
and 340 `draft_incomplete` outputs caused by missing S6 replay recordings for the revised
inputs. Source loading, parsing, screening, indexing and cross-reference construction ran.
This is a cache-coverage diagnostic, not a completed live meeting-generation test.

Program source was not modified. These results supplement the earlier 622 passing document
compatibility checks and the existing 103 passed, 2 skipped unit-test result.

## Evidence and reproduction

The result package contains live and replay run summaries, stage logs, JSON/Markdown/HTML
briefs, the 147 real model-response recordings, model digests, the six actual subset inputs,
the complete-meeting replay diagnostic, and matching case-paper fixtures. It excludes model
weights, runtime binaries, credentials and the isolated review database.

For reproduction, place the included `tests/cases/hamar_agendas` files at the repository
root, retaining their relative paths. The original compatible-agenda package supplies
the full Word and PDF notices as well. Start Ollama with the two configured models.

To run a complete agenda live, use record mode, for example:

```bash
BRIEFER_LLM_MODE=record .venv/bin/python -m briefer run tests/cases/hamar_agendas/hamar_digital_beredskap_2027/agenda.yaml
```

The six measured subset YAML files are in `live_inputs/`. Pass one of them to the same
command to repeat that subset. To reproduce the measured answers offline, copy the
`recordings/` contents into `data/llm_cache/` while preserving the subdirectories, and use
`BRIEFER_LLM_MODE=replay`. Do not treat an exit code alone as proof that the brief completed;
inspect the reported statuses and verification results.
