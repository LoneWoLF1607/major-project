def compute_metrics(ir: dict, source_path: str = "") -> dict:
    """
    Compute comprehensive metrics for a COBOL program:
    - paragraphs: number of paragraph definitions
    - performs: number of distinct PERFORM targets
    - files: number of FD/file definitions
    - complexity: enhanced metric including features
    - calls: number of subprogram calls
    - features: detected COBOL features
    - sql_count: number of SQL statements
    - cics_count: number of CICS commands
    - copybooks: number of copybook inclusions
    """
    # Basic metrics
    metrics = {
        "program": ir.get("program"),
        "num_paragraphs": len(ir.get("paragraphs", [])),
        "num_performs": len(ir.get("performs", [])),
        "num_files": len(ir.get("files", [])),
        "source": source_path,
        "features": ir.get("features", []),
        "num_calls": len(ir.get("calls", [])),
    }

    # Extract metadata metrics
    metadata = ir.get("metadata", {})
    metrics.update({
        "sql_count": metadata.get("sql_statements_count", 0),
        "cics_count": metadata.get("cics_commands_count", 0),
        "copybooks_count": metadata.get("copybooks_count", 0),
        "data_items_count": metadata.get("data_items_count", 0),
    })

    # Enhanced complexity calculation
    base_complexity = metrics["num_paragraphs"] + metrics["num_performs"]
    feature_complexity = sum(5 for feature in ["goto", "cics", "embedded_sql", "redefines", "object_cobol"] 
                           if feature in metrics["features"])
    file_complexity = metrics["num_files"] * 2
    call_complexity = metrics["num_calls"] * 3
    
    metrics["complexity"] = base_complexity + feature_complexity + file_complexity + call_complexity

    return metrics