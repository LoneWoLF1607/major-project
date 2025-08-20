
from fastapi import FastAPI, Query
from pathlib import Path
import json
from legacy_doc.parsers.proleap_client import ProLeapClient
from legacy_doc.analyzer.metrics import compute_metrics
from legacy_doc.analyzer.graphs import build_mermaid_callgraph
from legacy_doc.report.generate import generate_site
from legacy_doc.rules.engine import load_rules, evaluate_rules

app = FastAPI(title="Legacy Doc API", version="0.1.0")

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/analyze")
def analyze(src: str = Query(..., description="Path to COBOL directory"),
            out: str = Query("./out", description="Output directory"),
            bridge_url: str = Query(None, description="ProLeap bridge URL")):
    src_path = Path(src)
    out_path = Path(out)
    out_path.mkdir(parents=True, exist_ok=True)
    client = ProLeapClient(bridge_url)

    inventory = []
    rules = load_rules()
    ir_dir = out_path / "ir"
    ir_dir.mkdir(exist_ok=True)

    for p in src_path.rglob("*"):
        if p.suffix.lower() in (".cob", ".cbl", ".cpy"):
            ir = client.parse_file(str(p))
            metrics = compute_metrics(ir, source_path=str(p))
            advice = evaluate_rules(metrics, rules)
            item = {"path": str(p), "ir": ir, "metrics": metrics, "advice": advice}
            inventory.append(item)
            with open(ir_dir / (p.stem + ".json"), "w", encoding="utf-8") as f:
                json.dump(ir, f, indent=2)

    mermaid = build_mermaid_callgraph(inventory)
    (out_path / "graphs").mkdir(exist_ok=True)
    with open(out_path / "graphs" / "callgraph.mmd", "w", encoding="utf-8") as f:
        f.write(mermaid)

    generate_site(inventory, project_out=out_path, docs_dir=Path("docs"))
    return {"status": "ok", "count": len(inventory), "out": str(out_path)}
