import os
import json
import pandas as pd
from pathlib import Path

def main():
    manifests_dir = Path("manifests/examples")
    
    rows = []
    
    # Recursively find all json manifests
    for json_path in manifests_dir.rglob("*.json"):
        # skip schemas
        if "schema" in json_path.parts:
            continue
            
        with open(json_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                continue
                
        # Extract fields
        row = {
            "Manifest ID": data.get("id", ""),
            "Template": data.get("template", ""),
            "Source Document": data.get("provenance", {}).get("source_url", ""),
            "Section": data.get("provenance", {}).get("section_id", ""),
            "Action/Metric": "",
            "Operator": "",
            "Threshold": "",
            "Grace Days": data.get("context", {}).get("grace_days", ""),
            "Roles": str(data.get("roles", {}))
        }
        
        # Template specific logic
        if data.get("template") == "t-fin":
            row["Action/Metric"] = data.get("metric", {}).get("value", "")
            row["Operator"] = data.get("operator", {}).get("value", "")
            row["Threshold"] = data.get("threshold", {}).get("value", "")
        elif data.get("template") == "t-neg":
            row["Action/Metric"] = data.get("prohibitedAction", "")
            
        rows.append(row)
        
    df = pd.DataFrame(rows)
    
    # Save to Excel
    out_dir = Path("instances/generated")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "Lawyer_Review_View.xlsx"
    
    df.to_excel(out_file, index=False)
    print(f"Regenerated review sheet saved to {out_file}")

if __name__ == "__main__":
    main()
