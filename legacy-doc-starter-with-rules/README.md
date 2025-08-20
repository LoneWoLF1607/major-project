
# Legacy Doc — Modernization Assistant (Starter)

An MVP skeleton that scans COBOL sources, produces a JSON IR, basic metrics, Mermaid diagrams,
and a MkDocs site. It also ships a FastAPI server and a mock ProLeap bridge you can replace with the real parser.

## Quickstart

```bash
# 1) Create & activate venv (recommended)
python -m venv .venv && . .venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) (Optional) Start the mock 'ProLeap bridge' that returns a toy IR
python -m legacy_doc.parsers.proleap_bridge.mock_bridge --host 127.0.0.1 --port 9530

# 4) Generate docs from the sample COBOL into ./out
python -m legacy_doc.cli analyze samples/cobol ./out

# 5) View the generated MkDocs site locally
mkdocs serve -a 127.0.0.1:8008
# Then open http://127.0.0.1:8008
```

## FastAPI server

```bash
uvicorn legacy_doc.app.main:app --reload --port 8010
# POST /analyze?src=./samples/cobol&out=./out
```

## Swap in real ProLeap

Replace the mock bridge with a real HTTP service that returns a JSON AST/IR per COBOL file.
Then update `PROLEAP_URL` in `legacy_doc/parsers/proleap_client.py`.
