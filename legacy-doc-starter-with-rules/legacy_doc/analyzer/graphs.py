
def build_mermaid_callgraph(inventory: list[dict]) -> str:
    lines = ["graph TD"]
    for item in inventory:
        prog = item["ir"].get("program", "UNKNOWN")
        features = item["ir"].get("features", [])
        
        # Add program node with feature indicators
        feature_list = ", ".join(features[:3])  # Show first 3 features
        if len(features) > 3:
            feature_list += "..."
        node = f"{prog}([{prog}<br><small>{feature_list}</small>])"
        lines.append(f"    {node}")
        
        # Connect performs (paragraphs)
        for p in item["ir"].get("performs", []):
            pnode = f"{prog}_{p}"
            lines.append(f"    {prog} --> {pnode}[/{p}/]")
            
        # Add subprogram calls
        for call in item["ir"].get("calls", []):
            lines.append(f"    {prog} -.->|call| {call}")
            
    return "\n".join(lines)
