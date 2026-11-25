# 2026-11-24 — Upload the agenda separately from the case papers

**Request:** "Could we add the possibility to upload an agenda separate from the meeting's
attached files, but also keeping the old function." The team added: the old function is the
one built earlier today, which only accepts the agenda and the source material in one file.

**Ten clarifying questions.** The team accepted most defaults: one or more PDFs; code suggests
items per file and the organiser confirms, with a file allowed to belong to several items;
matching in the draft form; PDF/Word agendas only; warn but allow items without files; max 20
PDFs; title from the file name; no CLI. **Corrected by the team:** the agent proposed a
radio choice inside the draft form, with PDF defaulting to the old one-file behaviour and
Word to separate files. The team rejected that and asked for **separate upload positions**,
so neither file type picks the mode.

**Agent output (trimmed):** a second form on the front page (`POST /upload/separate`) leads
to the same draft form with a *Saksdokumenter* section. *Last opp og foreslå saker*
(`step=attach`) saves the PDFs read-only, and `agenda_import.suggest_items` looks for the
case number in the file name, or else in the first 3 pages. The form comes back pre-ticked,
with typed values and *Utelat* rows kept. *Lagre* (`step=save`) writes per-item attachments;
the agenda file itself is not attached. The preview lists processed items without files.
Attachment titles are screened for names like item titles. The old position's code path was
moved into shared helpers without changing its behaviour.

**Kept / corrected / rejected:**
- Kept: suggestions are code only (regex on the case number, no `193/26` for `93/26`) and
  are never applied without the organiser's tick.
- Corrected by the agent during the work: uploaded files were silently ignored. Form parts
  from `request.form()` are Starlette `UploadFile`s, and FastAPI's `UploadFile` is a subclass,
  so `isinstance(f, fastapi.UploadFile)` is always false. The new code checks Starlette's
  class.
- Found, not fixed (outside the approved plan): the old Word flow's optional *Saksdokumenter
  (PDF)* field uses the same `isinstance` check, has no test, and is probably never read.
- Not done: `draft_yaml` (CLI) was not given per-item files, since the team chose no CLI.
- Smoke test: the real Fylkesutvalget bundle was split in a scratch folder into the saksliste
  (pp. 1–2) and three case files with neutral names. All 6 items were read; each file was
  matched to the right case from its page text alone (PS 93, 95, 98/26); PS 94, 96 and 97/26
  were warned about in the preview; every attachment resolved.
