
from pathlib import Path
import json
from html import escape

def _advice_md(advice_list):
    if not advice_list:
        return ""
    # bullet list of "Rule: advice"
    lines = []
    for a in advice_list:
        rule = escape(a.get("rule", "Rule"))
        adv = escape(a.get("advice", ""))
        lines.append(f"- **{rule}** — {adv}")
    return "<br>".join(lines)

def generate_site(inventory: list[dict], project_out: Path, docs_dir: Path):
    docs_dir.mkdir(exist_ok=True, parents=True)
    # index
    index_md = ["# Legacy Doc Report", "", "Generated inventory, call graph, and modernization advice."]
    Path(docs_dir / "index.md").write_text("\n".join(index_md), encoding="utf-8")

    # inventory
    header = "| Program | Complexity | Paragraphs | Performs | Files | SQL | CICS | Features | Advice |"
    sep = "|---|---:|---:|---:|---:|---:|---:|---|---|"
    inv_lines = ["# Inventory", "", header, sep]
    
    for item in inventory:
        ir = item["ir"]
        m = item["metrics"]
        metadata = ir.get("metadata", {})
        features = ", ".join(ir.get("features", []))
        adv = _advice_md(item.get("advice"))
        
        inv_lines.append(
            f"| {ir.get('program')} | {m['complexity']} | {m['num_paragraphs']} | "
            f"{m['num_performs']} | {m['num_files']} | {metadata.get('sql_statements_count', 0)} | "
            f"{metadata.get('cics_commands_count', 0)} | {features} | {adv} |"
        )
    
    Path(docs_dir / "inventory.md").write_text("\n".join(inv_lines), encoding="utf-8")

    # callgraph (Mermaid)
    mermaid_path = project_out / "graphs" / "callgraph.mmd"
    if mermaid_path.exists():
        cg_md = ["# Call Graph", "", "```mermaid" , mermaid_path.read_text(encoding='utf-8'), "```" ]
        Path(docs_dir / "callgraph.md").write_text("\n".join(cg_md), encoding="utf-8")

    # modernization page (per-program details)
    mod_lines = ["# Modernization Advice", ""]
    for item in inventory:
        prog = item["ir"].get("program")
        mod_lines.append(f"## {prog}")
        if not item.get("advice"):
            mod_lines.append("_No rules matched._\n")
            continue
        for a in item["advice"]:
            mod_lines.append(f"- **{a.get('rule')}**: {a.get('advice')}")
        mod_lines.append("")
    Path(docs_dir / "modernization.md").write_text("\n".join(mod_lines), encoding="utf-8")
