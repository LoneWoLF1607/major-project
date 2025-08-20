from pathlib import Path
import requests
import os

DEFAULT_URL = os.environ.get("PROLEAP_URL", "http://127.0.0.1:9530")

class ProLeapClient:
    def __init__(self, url: str | None = None):
        self.url = url or DEFAULT_URL

    def parse_file(self, path: str):
        text = Path(path).read_text(encoding='utf-8', errors='ignore')
        try:
            r = requests.post(f"{self.url}/parse", json={"source": text}, timeout=30)
            r.raise_for_status()
            data = r.json()
            # Ensure all expected keys exist based on mock_bridge capabilities
            data.setdefault("program", Path(path).stem.upper())
            data.setdefault("files", [])
            data.setdefault("paragraphs", [])
            data.setdefault("performs", [])
            data.setdefault("calls", [])
            data.setdefault("features", [])
            data.setdefault("metadata", {
                "sql_statements_count": 0,
                "cics_commands_count": 0,
                "copybooks_count": 0,
                "data_items_count": 0
            })
            return data
        except Exception as e:
            return {
                "program": Path(path).stem.upper(),
                "files": [],
                "paragraphs": [],
                "performs": [],
                "calls": [],
                "features": [],
                "metadata": {
                    "sql_statements_count": 0,
                    "cics_commands_count": 0,
                    "copybooks_count": 0,
                    "data_items_count": 0
                }
            }
