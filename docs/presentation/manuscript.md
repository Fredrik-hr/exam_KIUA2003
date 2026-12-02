# Manuscript — Agenda Brief Builder (about 22 min, 11 slides)

Spoken script based on `speaker_notes.md` and `deck.html`. Numbers come from the replay eval of
28.11.2026 (`eval/runs/20261128-235456/`, gitignored) and `docs/results.md`.

**Speakers:** Member A — slides 1–4 and 7–8. Member B — slides 5–6 and 9–11.
Stage cues are in *[italics]*. Times are estimates at about 140 words per minute.

| Slide | Speaker | Time |
|---|---|---|
| 1 · Title and problem | Member A | 1:45 |
| 2 · Definition of success | Member A | 2:00 |
| 3 · Pipeline | Member A | 2:00 |
| 4 · A real call | Member A | 2:30 |
| 5 · Web UI 1 | Member B | 1:45 |
| 6 · Web UI 2 | Member B | 2:00 |
| 7 · Safety harness in layers | Member A | 2:00 |
| 8 · Layer 0 and the rules | Member A | 2:00 |
| 9 · Evaluation and stress tests | Member B | 2:00 |
| 10 · Unintended bug | Member B | 2:30 |
| 11 · Where we stand | Member B | 1:45 |
| **Total** | | **about 22:15** |

---

## 1 · Title and problem — Member A — ~1:45

Hi everyone. I'm Member A, and this is Member B. We're Group 9, and our project is the Agenda Brief
Builder: source-grounded briefs for county council meetings here in Innlandet.

*[click to the problem panel]*

Let me start with a real case. On the 29th of September 2026, Fylkesutvalget met. There were six
open items on the agenda, PS 93 to 98. To prepare, you get the case papers and attachments as one
published bundle. That bundle is 1,319 pages long.

And here's the problem. An agenda item is often just a title. The figure being decided, or the
passage a recommendation refers to, is somewhere in those 1,319 pages. You have to find it. And
this happens every meeting, all year. The search starts over each time.

Two groups need help with this. First, the meeting secretariat, who prepare the meeting. Second,
the elected representatives, who read the papers.

What we produce is one brief per item. A brief is a list of verbatim extracts. Each extract comes
with its page, the printed page label, the section it sits in, and a link that opens the PDF on
exactly that page.

*[point to the bottom line]*

And I want to be clear about the boundary. We copy text. We never summarise, interpret or
recommend. A brief is a supplement to the documents, never a replacement. And closed items are
never processed at all.

So what does "success" mean for a system like this?

---

## 2 · Definition of success — Member A — ~2:00

*[point to the extract card]*

This is one extract, exactly as we deliver it, from PS 93/26. At the top is the text: point one of
the proposed decision. Below it you see the segment ID, which tells us the document, page three and
segment nine. Then the physical page and the printed label, which here are both "3", and a deep
link to that page. Then the section path: *Fylkeskommunedirektørens innstilling til vedtak*. The
category is "decision", relevance is "direct", and the last line says why it was found: it matched
the search phrase «høring NOU 2026:4».

The key design principle is this. The model only picks segment IDs. Code copies the text from the
parsed page. There is no code path where model output ends up in the text field. So every extract
is verbatim by construction, not by hope.

*[point to V1–V7]*

On top of that we have seven hard rules, V1 to V7, checked by code, and they must hold one hundred
percent. The extract must be an exact substring of the cited page. Every number must be on that
page. The page label, the section and the link must all be right. The brief must validate against
its schema. And closed or out-of-scope items get zero model calls. If an extract fails V1 to V5, it
is removed and logged. It is never shown.

*[point to the quality panel]*

Then there's quality. We measure recall and precision against passages we labelled by hand. Each
case runs twice: once with the agenda as published, which is titles only, and once with a
description added, because real agendas often have only titles. Recall weighs more than precision.
A missed passage costs the reader more than an extra one the organiser can delete.

So how do we get from an agenda to a brief?

---

## 3 · Pipeline — Member A — ~2:00

*[gesture along the row of stages]*

Twelve stages. Two use a model. One is a person.

When an `agenda.yaml` lands in the inbox, a watcher picks it up and runs stages S0 to S10 without
anyone touching it. It loads and gates the agenda, fetches sources from an allowlist, parses them
into segments, screens for personal data, builds a BM25 search index and resolves cross-references.
Then the run stops at "awaiting review". Nothing leaves before a person approves it in S11. And the
kill switch can halt the run at any point.

*[point to S6 and S8]*

Only S6 and S8 use a language model. S6 understands the item and writes search queries in bokmål,
nynorsk and English. S7 retrieves up to forty candidate segments. S8 judges the relevance of each
one, and it returns segment IDs only, never text.

*[point to S7b]*

S7b is new on this branch. The proposed decision, the *innstilling*, is now found by code, not by
the model.

*[point to the three panels at the bottom]*

This is where context engineering comes in. Each call gets only what it needs. S6 sees one agenda
item, its task file and a glossary in three languages. S8 sees the item, its topic and one single
segment, wrapped in untrusted-content tags, plus the relevance rubric and our injection policy.

And no stage ever sees whole documents, other items, gold labels or API keys. We have a unit test
that fails if pipeline code even mentions the labels folder.

That's the design. Now let me show you what a call actually looks like.

---

## 4 · A real call — Member A — ~2:30

This is a real call for PS 93/26, from the titles-only agenda.

*[point to the S6 box]*

On the left is S6, running llama 3.2 with three billion parameters, at temperature zero with a fixed
seed. The system prompt is our task file, `task_item_understanding.md`, plus the glossary. The user
message holds only three things: the case number, the type, and the title, *Svar til høring av NOU
2026:4, Kjernekraft i Norge*. That's all the model gets.

The answer comes back as JSON, forced by a schema. A topic, and search queries in bokmål, nynorsk
and English: "kjernekraft i Norge", "nuclear power in Norway", "høring NOU 2026:4", and key terms.

*[point to the S8 box]*

On the right is S8, running qwen 2.5 with seven billion parameters. One call per candidate. The
system prompt tells it to judge one segment, with the rubric and the injection policy. The user
message is the agenda item, what it's about, and then one segment between
`untrusted_document_content` tags. Here it's the segment from the extract we saw on slide two.

The model returns three fields: relevance "direct", category "decision", and a short note. Nothing
else.

*[point to "Then code takes over"]*

Then code takes over. S9 copies the text of that segment from the parsed page, and S10 runs V1 to
V5. For this item, fifteen of sixteen extracts passed, and one was removed by V1. In total, 39
candidates were judged: eleven direct, five supporting and 23 not relevant.

*[point to the footer]*

Everything runs on local Ollama, so nothing leaves the machine. Every answer is cached under a hash
of the model, the messages and the schema. That's why our replay runs are deterministic. The full
request and response are in the repo, in `real_call_S6.json` and `real_call_S8.json`.

Member B will now show you how the organiser actually works with this.

---

## 5 · Web UI 1 — Member B — ~1:45

Thanks, Member A.

*[point to the import screenshot]*

Everything starts with the *møteinnkalling*, the meeting notice the organiser already has. They
upload it as a PDF or a Word file. Our importer reads the meeting header and the *saksliste*, and
turns it into a draft. Here it found all six items.

Now look at the Handling column. It has no default. For every single item, the organiser has to
choose: process, closed, out of scope, or omit. That's deliberate. If we guessed, a closed item
could slip through by accident. So the system never guesses what is closed. A person decides.

*[click to the meeting overview]*

Once the run is done, the organiser gets the meeting overview. There are three columns per item.
First, the agenda as we read it. Second, how the system understood it: the topic, and the searches
it ran in bokmål, nynorsk and English. Third, the brief itself, with the result of the source
check. For this meeting, 149 of 150 extracts passed.

That middle column matters. It lets the organiser see why the system searched for what it did. If
an extract looks odd, you can usually see the reason right there.

*[optional: switch to `.\make.ps1 ui` and show the same pages live]*

Then the organiser goes into each item.

---

## 6 · Web UI 2 — Member B — ~2:00

*[point to the item review screenshot]*

This is the item review. Each extract sits next to a render of the page it cites, so you can check
it against the original at a glance. The search words that matched are marked. And there's a "Why
this extract?" block. It shows the need-to-know category, the search that found it, and the
machine's note, clearly labelled as machine-written.

The organiser can remove, reorder, approve or reject. Every action is logged with the role, which
is "organiser", and the time. Never with a name.

*[point to the shared meeting PDF]*

When it's time to share, the organiser can export a meeting PDF. But it's blocked until every item
is either approved or rejected, and the organiser has ticked the personal-data check. That
confirmation is logged too. And we're honest about why this check is there: our name screen can't
see names inside running text. So a person has to look.

There's also an orientation view that gives one or two extracts per category, with the decision
first, for readers who just want the short version.

*[point to Techniques]*

A few words on how it's built. It's FastAPI with server-rendered Jinja templates, and no JavaScript
framework. PyMuPDF renders the cited pages as images and builds the meeting PDF. SQLite holds the
review state and the audit log. The interface is in bokmål, nynorsk and English, while extracts
always stay in the source language. Uploads are validated before they're saved, and there's an
optional passphrase, but no user accounts.

Member A will now take you through how we keep all of this safe.

---

## 7 · Safety harness in layers — Member A — ~2:00

Thanks, Member B.

*[gesture from top to bottom]*

Our safety harness has seven layers. Read it from top to bottom. The point is that every layer
points to a test file or a config that proves it. So it's more than a promise.

Layer zero is while we build. The coding agent works under our global `CLAUDE.md` and the project's
`AGENTS.md`. I'll come back to that on the next slide.

Layer one is input. The agenda has a strict schema, with no defaults for closed or in-scope. Sources
come from an allowlist, raw files are read-only and hashed, hidden text is stripped, and S3 screens
for personal data.

Layer two is the model. It only gets read-only tools. Document text is wrapped in untrusted tags
with an injection policy. Every answer has a JSON schema with length limits. A provider is refused
unless it's marked as GDPR-approved. And there's a budget: 60,000 tokens per item, one and a half
million per run, and two dollars.

Layer three is output. The model returns IDs, code copies text, V1 to V7 run on every extract, and
failures are removed and logged.

*[point to L4]*

Layer four is the kill switch. It halts the run on five measurable conditions: more than twenty
percent of extracts failing, the budget being exceeded, three model failures in a row, injection
text being selected, or a manual stop, using a `STOP` file or `BRIEFER_DISABLED=1`. It's checked
between every stage and every item.

Layer five is the human gate: only approved briefs export. And layer six is evaluation: a replay
harness, gold labels never on a pipeline path, and stress tests.

Now, layer zero.

---

## 8 · Layer 0 and the rules — Member A — ~2:00

*[point to the left panel]*

The coding agent also works behind an approval gate. Our global `CLAUDE.md` applies to every
project we do. Before any task, the agent asks five to ten clarifying questions, with suggested
defaults. Then it presents a plan with the files, diffs, commands and risks, and it waits for an
explicit "go". It only executes what was approved, and it stops and asks if anything new comes up.
It also writes handoff notes for a fresh session, and it suggests new rules when we keep correcting
the same thing, but it never adds them without asking.

On top of that, `AGENTS.md` adds the project's hard rules. For example: never touch the labels
folder, and never put model text into extracts.

This deck went through the same loop. The agent asked its questions, made a plan, and we changed
it: from twenty slides down to ten, at about two minutes each. Then a revised plan, and then "go".

The cost is slower starts. We have escape hatches, "skip questions" and "just do it", and our
prompt logs keep the corrections we made.

*[point to the table]*

The table maps each course rule to how we meet it. Sources, local fit, permission scoping, the
human gate and the kill switch are met or tested. Cost control actually fired on the 28th, and Member B
will show you that.

And we want to point out the honest gaps. Names inside running text are not detected, which is why
the export has that manual check. And the gitleaks hook for secrets is configured, but not
installed on this PC.

Member B will now show you the results.

---

## 9 · Evaluation and stress tests — Member B — ~2:00

*[point to the results table]*

This is our replay run from the 28th of November, on the real meeting with six items, against 83
gold passages.

The good news first. Every delivered extract is verbatim. Titles only went from 0.19 recall in
Compulsory 2 to 0.23 now, helped by S7b finding the *innstilling* by code. Only one of 150 extracts
was removed by V1 to V5.

The bad news: with a description, recall dropped to 0.01. And our targets are 0.65 for titles only
and 0.80 with a description, with 0.60 precision. We're not meeting them.

*[point to "What changed, and why"]*

But the drop with a description is not a model problem. PS 93/26 ran out of its own token budget,
and that stopped four other items that hadn't even started. That's an unintended bug, and our own
evaluation found it. We'll explain it on the next slide.

You'll also see that the live run on the 24th scored 0.05 with 114 calls, while replay gave 0.01
with 80 calls. They should agree, and the next slide shows why they don't.

*[point to the stress test table]*

On the right are our stress tests, in two classes. For model variance: the three-billion model in
the S8 loop repeated its query list until it hit the token limit, so we added length limits. And
notes with case and page numbers got fifteen extracts removed by V2, so now we drop the note and
keep the extract.

For input perturbation: hidden injection text, visible injection, a corrupt PDF and a malformed
agenda. Each one was broken on purpose, traced stage by stage, repaired, and verified by re-running
the harness.

Now, the bug.

---

## 10 · Unintended bug — Member B — ~2:30

One item's budget stopped the whole meeting, and replay could not see it. The cause comes in three
steps.

*[point to step 1]*

Step one. S8 judges one segment per call, so it repeats the item description in all forty or so
calls. With a description, a call costs about 1,500 tokens instead of about 1,230. So PS 93/26
reaches 59,952 tokens of its 60,000 budget.

*[point to step 2]*

Step two. The error handler can't tell a per-item overrun from a run overrun. It sets one run-wide
flag, and every item that hasn't started yet gets skipped. That's in `pipeline.py`, lines 251 and
173.

*[point to step 3]*

Step three. Two worker threads read that flag only when an item starts. So the result depends on
timing.

*[point to the live timeline]*

Look at the timelines. In the live run, model calls take seconds. Worker B finished PS 94/26 2.1
seconds before the flag was set. So PS 95/26 started in that gap and produced twenty extracts.

*[point to the replay timeline]*

In replay, calls take microseconds. Worker B finished PS 94/26 0.15 seconds after the flag. So PS
95/26 was skipped. PS 96 to 98 were skipped in both runs.

PS 93 and 94 are identical in both runs: same calls, same tokens. The live run's extra 34 calls are
exactly PS 95/26. So replay reproduces the model's answers faithfully, but not the scheduling.
That's a gap in our eval harness, and we think it's an honest result. A per-item cap ended up
acting as a run-wide kill switch that nobody designed.

*[point to "Planned repair"]*

The repair is planned but not done yet. A per-item overrun should end only that item. The run
budget keeps its run-wide stop. We'll add a unit test with two items where one overruns, make
replay order-independent, and then re-run both styles, live and replay.

So where does that leave us?

---

## 11 · Where we stand — Member B — ~1:45

The harness is safe and reproducible. But recall is far below target, and retrieval is the
bottleneck. Right now we search the whole 1,319-page bundle, so items pick up each other's text.

*[point to "Next"]*

Our next steps are clear. First, fix the budget bug and re-run with descriptions. Second, scope
each item to its own bookmark range in the PDF. Third, a second annotator who labels blind, so we
can report agreement. And fourth, multilingual dense retrieval next to BM25.

And our abandonment rule stands. If recall stays below 0.5 after two repairs, we keep the
retrieval, and hand the selection to a person.

*[point to the blue panel]*

Looking further ahead: the UI already logs every keep, remove, reorder, approve and reject per
extract. Those are natural preference pairs, where a kept extract beats a removed one. With
reinforcement learning from human feedback, for example DPO, or a reranker in front of it, the S8
judge can learn from every approved brief.

But with guardrails. The IDs-only rule stays. Gold labels never enter training, so evaluation stays
honest. Review data from real documents needs a GDPR check first. And we have to watch that it
learns what readers need, not one organiser's habits.

*[point to the three-line summary]*

So, in short: the model selects, code copies and checks, and a person approves.

*[point to the repository link]*

The code is on GitHub, at the link on the slide. Thank you. We're happy to take your questions.
