from types import SimpleNamespace as NS

from eval.harness import missing_sources


def _item(url, closed=False, in_scope=True):
    return NS(closed=closed, in_scope=in_scope, attachments=[NS(url=url)])


def test_missing_local_source_is_reported():
    agenda = NS(items=[_item("local:does_not_exist.pdf")])
    assert missing_sources(agenda) == ["does_not_exist.pdf"]


def test_closed_out_of_scope_and_remote_items_are_ignored():
    agenda = NS(items=[
        _item("local:closed_missing.pdf", closed=True),
        _item("local:out_of_scope_missing.pdf", in_scope=False),
        _item("https://example.org/doc.pdf"),
    ])
    assert missing_sources(agenda) == []


def test_missed_breakdown_tiers(tmp_path, monkeypatch, simple_pdf):
    """One gold passage per tier: selected, in other hits, search only, unreachable."""
    import json

    from briefer import paths
    from briefer.parse import parse
    from eval import harness, metrics

    sha = "ab" * 32
    doc = parse(simple_pdf, sha, "local:doc.pdf", "Doc")
    monkeypatch.setattr(paths, "DERIVED", tmp_path / "derived")
    (tmp_path / "derived" / sha).mkdir(parents=True)
    (tmp_path / "derived" / sha / "parsed_v9.json").write_text(doc.model_dump_json(),
                                                               encoding="utf-8")
    monkeypatch.setattr(metrics, "_doc", lambda url: __import__("fitz").open(simple_pdf))
    metrics._page.cache_clear()
    seg = {n: next(s for s in doc.segments if n in s.text)
           for n in ("Driftsrammen", "tabell 3", "Kontakt", "4.2")}
    out = tmp_path / "out"
    out.mkdir()
    ex = {"segment_id": seg["Driftsrammen"].id, "text": seg["Driftsrammen"].text,
          "physical_page": 1, "source_url": "local:doc.pdf#page=1", "found_via": "search"}
    (out / "PS_1_26.json").write_text(json.dumps({
        "case_no": "PS 1/26", "status": "awaiting_review", "extracts": [ex],
        "attachments": [{"url": "local:doc.pdf"}]}), encoding="utf-8")
    (out / "run_log.jsonl").write_text(json.dumps({
        "stage": "S7", "event": "candidates", "case_no": "PS 1/26",
        "candidates": [{"id": seg["tabell 3"].id}]}) + "\n", encoding="utf-8")
    summary = {"out_dir": str(out), "statuses": {"PS 1/26": "awaiting_review"},
               "documents": {doc.doc_id: {"path": f"x/{sha}.pdf", "url": "local:doc.pdf"}}}

    def gold(s):
        return {"document": "local:doc.pdf", "physical_page": s.page, "quote": s.text}
    labels = {"items": {"PS 1/26": {"expect": "passages", "passages": [
        gold(seg["Driftsrammen"]), gold(seg["tabell 3"]), gold(seg["Kontakt"]),
        gold(seg["4.2"])]}}}
    b = harness.missed_breakdown(summary, labels)
    # "Kontakt" carries an e-mail (personal-data flag) and "4.2" is a heading: unreachable.
    # The fixture is small, so S3 rejects the whole document: search reaches nothing.
    assert b == {"gold": 4, "selected": 1, "other_hits": 1, "search_only": 0,
                 "unreachable": 2}
