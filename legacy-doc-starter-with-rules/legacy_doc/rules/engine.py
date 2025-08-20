from __future__ import annotations
import yaml
from pathlib import Path
from typing import List, Dict, Any

def load_rules(path: str | None = None) -> list[dict]:
    path = path or str(Path(__file__).with_name("modernization.yaml"))
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return data.get("rules", [])

def _check(metrics: Dict[str, Any], cond: Dict[str, Any]) -> bool:
    ok = True
    # Complexity checks
    if "max_complexity" in cond:
        ok = ok and (metrics.get("complexity", 0) <= cond["max_complexity"])
    if "min_complexity" in cond:
        ok = ok and (metrics.get("complexity", 0) >= cond["min_complexity"])
    
    # Structure checks
    if "min_paragraphs" in cond:
        ok = ok and (metrics.get("num_paragraphs", 0) >= cond["min_paragraphs"])
    if "max_paragraphs" in cond:
        ok = ok and (metrics.get("num_paragraphs", 0) <= cond["max_paragraphs"])
    if "min_performs" in cond:
        ok = ok and (metrics.get("num_performs", 0) >= cond["min_performs"])
    if "max_files" in cond:
        ok = ok and (metrics.get("num_files", 0) <= cond["max_files"])
    if "min_files" in cond:
        ok = ok and (metrics.get("num_files", 0) >= cond["min_files"])
    if "min_calls" in cond:
        ok = ok and (metrics.get("num_calls", 0) >= cond["min_calls"])
    
    # Feature checks
    if "features" in cond:
        features_required = set(cond["features"])
        program_features = set(metrics.get("features", []))
        ok = ok and features_required.issubset(program_features)
    
    return ok

def evaluate_rules(metrics: Dict[str, Any], rules: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    hits = []
    for rule in rules:
        cond = rule.get("if", {})
        if _check(metrics, cond):
            hits.append({
                "rule": rule.get("name", "Unnamed"),
                "advice": rule.get("advise", "").strip()
            })
    return hits
