import json
import os
import shutil
import typer
from pathlib import Path
from legacy_doc.parsers.proleap_client import ProLeapClient
from legacy_doc.analyzer.metrics import compute_metrics
from legacy_doc.analyzer.graphs import build_mermaid_callgraph
from legacy_doc.rules.engine import load_rules, evaluate_rules
from legacy_doc.report.generate import generate_site

app = typer.Typer(help="Legacy Doc — COBOL discovery & modernization report generator")

@app.command()
def analyze(
    src_path: Path = typer.Argument(..., help="Path to COBOL source folder"),
    out_path: Path = typer.Option(Path("./out"), help="Output folder for artifacts"),
    bridge_url: str = typer.Option(None, help="Override ProLeap bridge URL"),
    rules_file: Path = typer.Option(None, help="Custom modernization rules file")
):
    """
    Analyze COBOL source code and generate modernization reports
    """
    out_path.mkdir(parents=True, exist_ok=True)
    
    client = ProLeapClient(bridge_url)
    rules = load_rules(str(rules_file) if rules_file else None)
    
    inventory = []
    ir_dir = out_path / "ir"
    ir_dir.mkdir(exist_ok=True)
    
    # Process all COBOL files
    for p in src_path.rglob("*"):
        if p.suffix.lower() in (".cob", ".cbl", ".cpy"):
            typer.echo(f"Processing {p}")
            ir = client.parse_file(str(p))
            metrics = compute_metrics(ir, source_path=str(p))
            advice = evaluate_rules(metrics, rules)
            
            item = {
                "path": str(p),
                "ir": ir,
                "metrics": metrics,
                "advice": advice
            }
            inventory.append(item)
            
            # Save intermediate results
            with open(ir_dir / (p.stem + ".json"), "w", encoding="utf-8") as f:
                json.dump(ir, f, indent=2)
    
    # Generate visualizations and reports
    mermaid = build_mermaid_callgraph(inventory)
    graphs_dir = out_path / "graphs"
    graphs_dir.mkdir(exist_ok=True)
    (graphs_dir / "callgraph.mmd").write_text(mermaid, encoding="utf-8")
    
    # Generate documentation site
    generate_site(inventory, project_out=out_path, docs_dir=out_path / "docs")
    
    typer.secho(f"Analysis complete. Generated reports in: {out_path}", fg=typer.colors.GREEN)

@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", help="Host to bind to"),
    port: int = typer.Option(8010, help="Port to listen on")
):
    """Run FastAPI app."""
    import uvicorn
    uvicorn.run("legacy_doc.app.main:app", host=host, port=port, reload=True)

if __name__ == "__main__":
    app()