# MCP Traceview

<p align="center"><img src="assets/banner.svg" alt="MCP Traceview animated banner" width="100%"></p>

**An offline analyzer for newline-delimited MCP / JSON-RPC 2.0 captures.** It pairs requests with responses, counts methods and errors, and calculates latency when timestamps are present.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white) ![Dependencies](https://img.shields.io/badge/Dependencies-Standard%20Library-16A34A) ![License](https://img.shields.io/badge/License-MIT-8B5CF6)

## Why it exists

When an MCP server misbehaves, a raw stdio transcript can be difficult to scan. MCP Traceview turns a JSONL capture into a compact report without invoking a model, connecting to a server, or printing tool payloads.

## Features

- Pairs JSON-RPC requests and responses by ID, preserving string-versus-number IDs.
- Counts notifications, RPC errors, orphan responses and unfinished requests.
- Reports method counts and latency statistics when timestamps are available.
- Detects malformed JSON, non-2.0 messages and reused outstanding IDs.
- Offers JSON output and a strict exit code for CI.
- Does not print request parameters or response bodies.

## Requirements and run

Python 3.10 or newer. No package installation or API key is required.

```bash
python3 main.py capture.jsonl
python3 main.py capture.jsonl --json
python3 main.py capture.jsonl --strict
```

## Capture format

Each line is one JSON-RPC message. Add an ISO-8601 `timestamp` field to request and response messages if you want latency measurements:

```json
{"jsonrpc":"2.0","id":7,"method":"tools/list","timestamp":"2026-12-02T09:00:00Z"}
{"jsonrpc":"2.0","id":7,"result":{"tools":[]},"timestamp":"2026-12-02T09:00:00.125Z"}
```

The example deliberately omits real tool arguments and results. Sanitize credentials and private user data before sharing real captures.

## Output

The text report is suitable for quick inspection. `--json` includes per-call method, ID, pairing lines, error status and latency, but not message payloads. `--strict` returns status 1 if the capture contains pairing or protocol issues.

## Layout

- `main.py` — CLI and analyzer
- `tests/test_main.py` — unit tests
- `assets/banner.svg` — animated README artwork
- `.github/workflows/tests.yml` — automated test workflow

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

Bug reports and focused pull requests are welcome. Include a small sanitized JSONL fixture for parser changes.

## License

MIT. See [LICENSE](LICENSE).
