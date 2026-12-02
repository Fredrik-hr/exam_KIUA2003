"""Budget scope (stress test, class 4): an item's own token cap must end that item only.

Before the fix, BudgetExceeded for one item set a run-wide flag, so whether the *next* item ran
depended on which worker started first (24 Nov live run vs 28 Nov replay of PS 93/26 and
PS 95/26). These tests fix the worker order with one worker and run both orders."""
from pathlib import Path

import pytest

from briefer import agent, pipeline, understand
from briefer.agent import AgentResult
from briefer.llm import BudgetExceeded

ROOT = Path(__file__).resolve().parents[2]
PDF = "local:tests/cases/edge_documents/okonomiplan_nn.pdf"


def _agenda(tmp_path: Path, order: list[str]) -> Path:
    items = "".join(f"""
  - case_no: "{c}"
    type: case
    title: "Økonomiplan for vidaregåande skular"
    attachments:
      - title: "Økonomiplanutkast (syntetisk, nynorsk)"
        url: "{PDF}"
    closed: false
    in_scope: true
""" for c in order)
    p = tmp_path / "agenda.yaml"
    p.write_text(f"""meeting:
  id: budget_scope
  body: "Testutval (syntetisk)"
  municipality: "Innlandet fylkeskommune"
  date: 2026-12-02
  written_standard: nn
  synthetic: true

items:{items}""", encoding="utf-8")
    return p


@pytest.fixture
def fake_models(monkeypatch, tmp_data):
    """S6 raises a budget stop for item 'PS 1/26'; S8 keeps the first candidate."""
    state = {"scope": "item"}

    def fake_understand(item, llm):
        if item.case_no == "PS 1/26":
            raise BudgetExceeded(f"{state['scope']} budget exhausted", scope=state["scope"])
        return {"queries": [{"text": "skule økonomiplan"}], "key_terms": []}

    def fake_pointwise(item, und, cands, llm, lang):
        if not cands:
            return AgentResult(nothing_found=True, selections=[])
        sid = cands[0].seg.id
        return AgentResult(nothing_found=False, selections=[
            {"segment_id": sid, "relevance": "direct", "note": "", "category": "background"}],
            found_via={sid: "search"}, queries={sid: None})

    monkeypatch.setattr(understand, "understand", fake_understand)
    monkeypatch.setattr(agent, "run_pointwise", fake_pointwise)
    monkeypatch.setattr(pipeline, "ITEM_WORKERS", 1)
    monkeypatch.setattr(pipeline.paths, "config", _pointwise_config(pipeline.paths.config))
    return state


def _pointwise_config(real):
    def config(name):
        cfg = real(name)
        if name == "llm":
            cfg = {**cfg, "stages": {**cfg["stages"],
                                     "S8": {**cfg["stages"]["S8"], "strategy": "pointwise"}}}
        return cfg
    return config


@pytest.mark.parametrize("order", [["PS 1/26", "PS 2/26"], ["PS 2/26", "PS 1/26"]])
def test_item_cap_ends_only_that_item(fake_models, tmp_path, order):
    summary = pipeline.run(_agenda(tmp_path, order), out_root=tmp_path / "runs")
    assert summary["statuses"]["PS 1/26"] == "draft_incomplete"
    assert summary["statuses"]["PS 2/26"] == "awaiting_review"
    assert summary["budget_exceeded"] is None  # no run-wide stop was recorded


def test_run_cap_stops_items_not_yet_started(fake_models, tmp_path):
    fake_models["scope"] = "run"
    summary = pipeline.run(_agenda(tmp_path, ["PS 1/26", "PS 2/26"]),
                           out_root=tmp_path / "runs")
    assert summary["statuses"] == {"PS 1/26": "draft_incomplete",
                                   "PS 2/26": "draft_incomplete"}
    assert summary["budget_exceeded"]
