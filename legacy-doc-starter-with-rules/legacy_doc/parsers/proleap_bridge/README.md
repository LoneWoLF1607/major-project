
# ProLeap Bridge (Mock)

This directory contains a *mock* HTTP bridge that pretends to be a COBOL parser.
Replace it with a real Java service that wraps ProLeap and returns a JSON IR.

Run:
```bash
python -m legacy_doc.parsers.proleap_bridge.mock_bridge --host 127.0.0.1 --port 9530
```
