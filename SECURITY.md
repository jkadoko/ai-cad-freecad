# Security Policy

## Public Repository Boundary
`FreeCAD-Agent` is a public open-source AI CAD research repository. Strict separation is maintained between source code / curated public benchmarks and local credentials or runtime scratch data.

## What Is NOT Committed to This Repository
- `.env` or `.env.local` files or any file containing LLM / cloud API keys
- Local databases (`*.db`, `*.sqlite`, `*.sqlite3`)
- Raw scraped reference data in `data/*` (unless explicitly curated and licensed for public release in `examples/`)
- Temporary FreeCAD backup files (`*.FCBak`, `*.fcbak`) and local execution logs (`logs/`, `*.log`, `output/`)

## Data Classification
| Data Type | Storage | Committed to Git |
|---|---|---|
| LLM API keys (`GEMINI_API_KEY`, `OPENAI_API_KEY`, etc.) | `.env` / `.env.local` (local only) | Never |
| Raw reference scrapes & local test prompts | `data/` (local only) | Never (ignored by default) |
| Transient CAD outputs & logs | `output/`, `logs/` (local only) | Never |
| Source code, tests & documentation | `src/`, `tests/`, `docs/` | Yes |
| Curated public CAD examples & exports | `examples/` (when published) | Yes |
| Environment variable template | `.env.example` | Yes |

## Reporting a Vulnerability
If you discover a security issue or accidental credential exposure, please open a GitHub issue marked **[SECURITY]** without including sensitive credentials or personal data in the issue body.
