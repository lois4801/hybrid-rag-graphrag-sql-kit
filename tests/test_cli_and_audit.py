import json

from hybrid_rag_graphrag_sql_kit.audit import run_audit
from hybrid_rag_graphrag_sql_kit.cli import main


def test_audit_report_passes() -> None:
    report = run_audit()
    assert report["passed"] is True
    assert report["hybrid_rag"]["top_hit"] == "route-7"
    assert report["graph_rag"]["entities_reached"] == 3
    assert report["guarded_sql"]["mutations_blocked"] == 3


def test_cli_audit_emits_valid_json(capsys) -> None:
    code = main(["audit"])
    assert code == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["suite"] == "hybrid-rag-graphrag-sql-kit"
    assert payload["passed"] is True
