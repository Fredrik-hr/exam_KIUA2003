"""S11 review pool: other hits, search and coverage stay inside the item's documents and
never expose segments flagged for personal data."""

import json

import pytest

from briefer import privacy, review_pool, verify
from briefer.parse import parse

from .conftest import make_pdf


@pytest.fixture
def doc(simple_pdf):
    d = parse(simple_pdf, "ab" * 32, "local:doc.pdf", "Doc")
    d, _ = privacy.screen(d)
    # The tiny fixture is "rejected" (1 of 5 segments has personal data); keep it searchable
    # here so the test can check that the flagged segment itself never reaches the pool.
    return d.model_copy(update={"rejected": None})


def _cands(d, *needles):
    out = []
    for i, n in enumerate(needles):
        seg = next(s for s in d.segments if n in s.text)
        out.append({"id": seg.id, "score": 1.0 / (i + 1), "via": "search", "query": "drift"})
    return out


def test_other_hits_exclude_selected_and_keep_s7_rank(doc):
    cands = _cands(doc, "Driftsrammen", "tabell 3")
    selected = [{"segment_id": cands[0]["id"]}]
    pool = review_pool.build("PS 1/26", {doc.doc_id}, {doc.doc_id: doc}, cands, selected)
    assert [h["segment_id"] for h in pool["other_hits"]] == [cands[1]["id"]]
    assert pool["other_hits"][0]["rank"] == 2


def test_coverage_counts_and_sections_without_hits(doc):
    cands = _cands(doc, "Driftsrammen")
    pool = review_pool.build("PS 1/26", {doc.doc_id}, {doc.doc_id: doc}, cands,
                             [{"segment_id": cands[0]["id"]}])
    by_sec = {tuple(g["section"]): g for g in pool["coverage"]}
    budget = next(g for k, g in by_sec.items() if k and k[0].startswith("4 Driftsbudsjett")
                  and len(k) == 1)
    assert budget["candidates"] == 1 and budget["selected"] == 1
    assert any(g["candidates"] == 0 for g in pool["coverage"])
    assert sum(g["segments"] for g in pool["coverage"]) == len(
        review_pool.screened_for_review(doc).segments)


def test_flagged_and_heading_segments_never_in_pool(doc, tmp_path):
    flagged = [s for s in doc.segments if not privacy.indexable(s)]
    assert flagged, "fixture should contain a segment with personal data"
    review_pool.write_docs(tmp_path, {doc.doc_id: doc})
    pool = review_pool.build("PS 1/26", {doc.doc_id}, {doc.doc_id: doc}, [], [])
    review_pool.pool_path(tmp_path, "PS_1_26").write_text(json.dumps(pool), encoding="utf-8")
    loaded = review_pool.load(tmp_path, "PS_1_26", {doc.doc_id: {"path": "x.pdf"}})
    ids = loaded.segment_ids
    assert not ids & {s.id for s in flagged}
    assert not ids & {s.id for s in doc.segments if s.kind == "heading"}
    assert all(s.id in ids for s, _ in loaded.search("example ola tlf"))


def test_search_and_extract_are_built_by_code(tmp_path, monkeypatch):
    # BM25 needs more than two paragraphs: with two, a word in one of them gets IDF 0.
    k = (0, 0, 0)
    pdf = make_pdf(tmp_path / "doc.pdf", [
        [("4 Driftsbudsjett", 18, True, k),
         ("Driftsrammen for opplæring er 1 234,5 mill. kr i 2027.", 11, False, k),
         ("Investeringene gjelder veier og bruer i hele fylket.", 11, False, k),
         ("Kollektivtilbudet videreføres på dagens nivå.", 11, False, k)],
        [("4.2 Opplæring", 14, True, k),
         ("Se tabell 3 og jf. kap. 4 for detaljer om skolene.", 11, False, k),
         ("Tannhelsetjenesten får uendret ramme.", 11, False, k)],
    ], label_offset=0)
    doc = parse(pdf, "ab" * 32, "local:doc.pdf", "Doc")
    monkeypatch.setattr(verify, "_url_ok", lambda url: url == "local:doc.pdf")
    review_pool.write_docs(tmp_path, {doc.doc_id: doc})
    pool = review_pool.build("PS 1/26", {doc.doc_id}, {doc.doc_id: doc}, [], [])
    review_pool.pool_path(tmp_path, "PS_1_26").write_text(json.dumps(pool), encoding="utf-8")
    loaded = review_pool.load(tmp_path, "PS_1_26", {doc.doc_id: {"path": str(pdf)}})
    hits = loaded.search("skolene detaljer")
    assert hits and "skolene" in hits[0][0].text
    e = loaded.extract(hits[0][0].id, "search", "background")
    assert e.text == hits[0][0].text and e.found_via == "reviewer:search"
    assert e.matched_query is None and e.note == "" and e.category == "background"
    assert verify.check_extract(e, loaded.source_docs()) == []
    with pytest.raises(ValueError):
        loaded.extract(hits[0][0].id, "model", None)


def test_load_returns_none_for_old_runs(tmp_path):
    assert review_pool.load(tmp_path, "PS_1_26", {}) is None


def test_case_marker_marks_own_item_sections():
    m = review_pool._case_marker("PS 93/26")
    assert m.search("PS 93/26 Regional plan") and not m.search("PS 193/26")
