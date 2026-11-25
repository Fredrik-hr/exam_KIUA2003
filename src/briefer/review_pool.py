"""S11 — Review pool: what the reviewer can look at beyond the selected extracts.

The tutor's point: a passage that was never selected is invisible to the reviewer. The pool
makes three things reviewable, all by code and without model calls:

- other hits: S7 candidates that S8 (or verification) left out, in S7 score order;
- search: BM25 over the item's own documents (only segments the pipeline may index);
- coverage: per section, how many segments, S7 candidates and selected extracts it has.

The pipeline writes `review_pool/<case>.json` per item and, once per run, the privacy-screened
documents (`review_pool/docs/<doc_id>.json`, indexable non-heading segments only). The review UI
reads them back; an added extract is built by `assemble.extract_for` (text copied from the
segment, never typed) and must pass V1–V5 before it is kept.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import assemble, verify
from .index import Index
from .models import Extract, ParsedDoc
from .privacy import indexable

SEARCH_K = 20
COVERAGE_DEPTH = 2
SOURCES = ("other_hit", "search")
CATEGORIES = ("decision", "background", "consequences", "assessment", "input", "other")


def screened_for_review(doc: ParsedDoc) -> ParsedDoc:
    """The document as the reviewer may search it: no flagged segments, no headings."""
    return doc.model_copy(update={"segments": [
        s for s in doc.segments if indexable(s) and s.kind != "heading"]})


def write_docs(out_dir: Path, docs: dict[str, ParsedDoc]) -> None:
    d = out_dir / "review_pool" / "docs"
    d.mkdir(parents=True, exist_ok=True)
    for doc_id, doc in docs.items():
        if not doc.rejected:
            (d / f"{doc_id}.json").write_text(screened_for_review(doc).model_dump_json(),
                                              encoding="utf-8")


def _case_marker(case_no: str) -> re.Pattern | None:
    m = re.search(r"(\d+)\s*/\s*(\d+)", case_no)
    return re.compile(rf"(?<!\d){m.group(1)}\s*/\s*{m.group(2)}(?!\d)") if m else None


def build(case_no: str, doc_ids: set[str], docs: dict[str, ParsedDoc],
          candidates: list[dict], extracts: list[dict]) -> dict:
    """`candidates`: [{"id", "score", "via", "query"}] from S7; `extracts`: the verified ones."""
    chosen = {e["segment_id"] for e in extracts}
    ranked = sorted(candidates, key=lambda c: c["score"], reverse=True)
    other = [{"segment_id": c["id"], "rank": r, "score": round(c["score"], 4), "via": c["via"],
              "query": c.get("query")}
             for r, c in enumerate(ranked, 1) if c["id"] not in chosen]
    cand_ids = {c["id"] for c in candidates}
    marker = _case_marker(case_no)
    groups: dict[tuple, dict] = {}
    for doc_id in sorted(doc_ids):
        for s in screened_for_review(docs[doc_id]).segments:
            key = (doc_id, tuple(s.section_path[:COVERAGE_DEPTH]))
            g = groups.setdefault(key, {
                "doc_id": doc_id, "section": list(key[1]), "first_page": s.page,
                "last_page": s.page, "seq": s.seq, "segments": 0, "candidates": 0,
                "selected": 0,
                "own_item": bool(marker and any(marker.search(p) for p in key[1]))})
            g["first_page"] = min(g["first_page"], s.page)
            g["last_page"] = max(g["last_page"], s.page)
            g["seq"] = min(g["seq"], s.seq)
            g["segments"] += 1
            g["candidates"] += s.id in cand_ids
            g["selected"] += s.id in chosen
    coverage = sorted(groups.values(), key=lambda g: (not g["own_item"], g["doc_id"], g["seq"]))
    for g in coverage:
        del g["seq"]
    return {"case_no": case_no, "doc_ids": sorted(doc_ids), "other_hits": other,
            "coverage": coverage}


def pool_path(out_dir: Path, case_slug: str) -> Path:
    return out_dir / "review_pool" / f"{case_slug}.json"


@dataclass
class Pool:
    data: dict
    docs: dict[str, ParsedDoc]
    pdf_paths: dict[str, Path]
    _index: Index | None = field(default=None, init=False)

    @property
    def by_id(self) -> dict:
        return {s.id: s for d in self.docs.values() for s in d.segments}

    @property
    def segment_ids(self) -> set[str]:
        return set(self.by_id)

    def other_hits(self) -> list[dict]:
        by_id = self.by_id
        return [{**h, "segment": by_id[h["segment_id"]]} for h in self.data["other_hits"]
                if h["segment_id"] in by_id]

    def search(self, query: str, k: int = SEARCH_K) -> list[tuple]:
        if self._index is None:
            self._index = Index([s for d in self.docs.values() for s in d.segments])
        return self._index.search(query, k)

    def extract(self, segment_id: str, source: str, category: str | None) -> Extract:
        if source not in SOURCES:
            raise ValueError(f"unknown source {source!r}")
        if category not in CATEGORIES:
            category = "other"
        seg = self.by_id[segment_id]
        query = None
        if source == "other_hit":  # the pipeline's own search phrase, never the reviewer's
            query = next((h["query"] for h in self.data["other_hits"]
                          if h["segment_id"] == segment_id), None)
        return assemble.extract_for(seg, self.docs[seg.doc_id], "supporting",
                                    f"reviewer:{source}", "", category, query)

    def source_docs(self) -> verify.SourceDocs:
        return verify.SourceDocs({k: (self.docs[k], self.pdf_paths[k]) for k in self.docs})


def load(out_dir: Path, case_slug: str, documents: dict) -> Pool | None:
    """`documents`: run.json's {doc_id: {"path", ...}}. None for runs made before S11."""
    p = pool_path(out_dir, case_slug)
    if not p.exists():
        return None
    data = json.loads(p.read_text(encoding="utf-8"))
    docs, pdfs = {}, {}
    for doc_id in data["doc_ids"]:
        f = out_dir / "review_pool" / "docs" / f"{doc_id}.json"
        if f.exists() and doc_id in documents:
            docs[doc_id] = ParsedDoc.model_validate_json(f.read_text(encoding="utf-8"))
            pdfs[doc_id] = Path(documents[doc_id]["path"])
    return Pool(data, docs, pdfs)
