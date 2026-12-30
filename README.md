# Application Memory MCP (`v1.0.0`)

[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Upstream Base](https://img.shields.io/badge/upstream-codebase--memory--mcp_v0.13.0-blue)](https://github.com/DeusData/codebase-memory-mcp/releases/tag/v0.13.0)
[![MCP Tools](https://img.shields.io/badge/MCP_tools-29-purple)](#mcp-tools-29)
[![Languages](https://img.shields.io/badge/languages-165-orange)](https://github.com/DeusData/codebase-memory-mcp)
[![Databases](https://img.shields.io/badge/databases-PostgreSQL_%7C_MySQL_%7C_SQLite_%7C_MongoDB-blue)](#database-knowledge-graph--erd)
[![Pure C](https://img.shields.io/badge/pure_C-no_language_runtime-blue)](#build-from-source)

**Full-stack local application intelligence for AI coding agents via MCP.**

Built on top of **[codebase-memory-mcp](https://github.com/DeusData/codebase-memory-mcp) `v0.13.0`** (pure C, 165 tree-sitter grammars, Hybrid LSP, docs/ADR/IaC linking, Smart CI test-impact selection), **Application Memory MCP** adds:

1. **Database Knowledge Graph & ERD** — one-time introspection of **PostgreSQL, MySQL, SQLite, and MongoDB** schemas (tables, columns, PKs, FKs, indexes, domain-aware coherent sample rows) stored offline inside the project knowledge graph, plus instant **Mermaid ERD** generation.
2. **Engineering Context & Correction Memory Pipeline** — isolated `history_<project>.db` store for session timelines, change/failure correlations, correction memory (`Change → Failure → Fix`), and candidate engineering patterns.
3. **Dual Embedded Web UI (`127.0.0.1:9749`)** — **both** UIs ship embedded in the single native binary with one-click switching:
   - **`/` — CBM Lens (`v0.13.0`)**: Monaco source reader, architecture map, 3D Galaxy graph, routes, hotspots, index coverage, ADR editor, and optional local browser AI. Click **`DB & Context`** in the header to switch.
   - **`/workspace/` — Application Memory Workspace**: 3D Graph Explorer, **Workbench-style Database Schema & interactive ERD visualizer** (smooth pan/zoom), **Context Timeline**, and **Orchestrator Pipeline** view. Click **`← CBM Lens`** in the header to switch back.

> **100% Local:** Source indexing, database graph queries, engineering memory, and both UIs run locally on loopback (`127.0.0.1`). No hosted service or API key required.

---

## Quick Start

### 1. Install (Windows x64)

Download `application-memory-mcp-v1.0.0-windows-amd64.zip` from [GitHub Releases](https://github.com/tajinderdev/application-memory-mcp/releases), verify against `SHA256SUMS.txt`, extract, and place `application-memory-mcp.exe` on your `PATH` (for example `%USERPROFILE%\.local\bin\application-memory-mcp.exe`).

Or run the PowerShell installer:

```powershell
Invoke-WebRequest -Uri https://raw.githubusercontent.com/tajinderdev/application-memory-mcp/main/install.ps1 -OutFile install.ps1
Unblock-File .\install.ps1
.\install.ps1
```

### 2. Configure Your AI Agent

Run automatic setup across supported MCP clients:

```powershell
application-memory-mcp install
```

Or add it manually to your MCP client config:

```json
{
  "mcpServers": {
    "application-memory-mcp": {
      "command": "C:/Users/<you>/.local/bin/application-memory-mcp.exe"
    }
  }
}
```

### 3. Start the Daemon & Dual UI

```powershell
application-memory-mcp --ui=true --port=9749
application-memory-mcp daemon start
```

Open either interface in your browser:
- **CBM Lens:** `http://127.0.0.1:9749/`
- **DB ERD / Context / Orchestrator Workspace:** `http://127.0.0.1:9749/workspace/`

> **Upgrading from an earlier version:** Existing project databases in `~/.cache/codebase-memory-mcp/` are preserved automatically. On first access, `v0.13.0` triggers a one-time full re-index to adopt the upgraded index format.

---

## What's Added Beyond Upstream `v0.13.0`

### Database Knowledge Graph & ERD
- **`src/database/`** — introspectors for PostgreSQL, MySQL, SQLite, and MongoDB (`db_introspect.c`, `db_*_introspect.c`, `erd_generator.c`).
- Introspect once, query offline forever with zero persistent database connections.
- Visualized in **`/workspace/`** with a Workbench-style ERD canvas (table cards, FK relation connectors, smooth mouse-drag pan & zoom) and table sample preview.

### Engineering Context & Correction Memory
- **`src/store/history_store.c`**, **`src/foundation/http_client.c`**, **`src/mcp/{event_ingest,change_correlation,failure_correlation,correction_memory,orchestrator}.c`**.
- Stores session history in an isolated `history_<project>.db` SQLite store (never pollutes the code graph).
- Surfaces `CHANGE_CORRELATION`, `FAILURE_CORRELATION`, `CORRECTION_MEMORY`, and candidate `ENGINEERING_PATTERN` records in both MCP tools and `/api/layout-context` → **`/workspace/` Context Timeline & Orchestrator Pipeline**.

### Dual UI Architecture
- **`graph-ui/`** — upstream **CBM Lens** (`v0.13.0`), built to `/` with a **`DB & Context`** header switcher.
- **`graph-ui-legacy/`** — **Application Memory Workspace**, built with Vite `base: "/workspace/"` and a **`← CBM Lens`** header switcher.
- **`scripts/embed_dual_ui.py`** — stages both built frontends into one asset table (`src/ui/embedded_assets.c`) with SHA-256 incremental caching.

---

## MCP Tools (29)

### Codebase Intelligence (17 — from `codebase-memory-mcp v0.13.0`)
| Tool | Purpose |
|---|---|
| `index_repository` | Index a repository (`full`, `moderate`, `fast`, `cross-repo-intelligence`) |
| `search_graph` | BM25, regex, and semantic symbol search |
| `query_graph` | Read-only Cypher queries for multi-hop/aggregation analysis |
| `trace_path` | Inbound/outbound call, data-flow, and cross-service traces |
| `get_code_snippet` | Read symbol source (`auto`, `full`, outline modes) |
| `get_file_outline` | Declaration outline for a repository-relative file |
| `get_graph_schema` | Node label and edge type counts (+ properties with `diagnostics=full`) |
| `compare_graphs` | Diff two indexed graph snapshots |
| `get_architecture` | Static architecture summary, hotspots, boundaries, and packages |
| `search_code` | Graph-ranked text search across indexed files |
| `list_projects` | List all indexed projects |
| `delete_project` | Remove a project index |
| `index_status` | Readiness, counts, watch state, coverage gaps, doc links |
| `check_index_coverage` | Exact-path/scope parse coverage and freshness report |
| `detect_changes` | Git-diff impact analysis and Smart CI test selection |
| `manage_adr` | Read/write Architecture Decision Records |
| `ingest_traces` | Record observed runtime call traces |

### Database Knowledge Graph & ERD (5)
| Tool | Purpose |
|---|---|
| `index_database` | One-time schema & coherent sample introspection (`postgres`, `mysql`, `sqlite`, `mongodb`) |
| `get_database_schema` | Query cached tables, columns, PKs, FKs, indexes offline |
| `generate_db_erd` | Generate Mermaid ER diagrams from the cached graph |
| `get_table_data` | Retrieve cached sample or lookup table rows |
| `search_database_graph` | Search tables, columns, indexes, and foreign keys |

### Engineering Context & Memory (7)
| Tool | Purpose |
|---|---|
| `index_context` | Ingest historical session transcripts into `history_<project>.db` |
| `get_engineering_context` | Unified view combining code graph, DB graph, and agent memory |
| `inspect_session` | Inspect raw ordered event timeline for a session |
| `inspect_change_impact` | Query recent `CHANGE_CORRELATION` events |
| `inspect_related_failures` | Query recent `FAILURE_CORRELATION` events |
| `inspect_correction_history` | Query `CORRECTION_MEMORY` (`Change → Failure → Fix`) records |
| `inspect_engineering_patterns` | Query candidate `ENGINEERING_PATTERN` records |

---

## Security

The embedded HTTP server (`127.0.0.1` loopback only) enforces strict security guards:
- **Read-only `/rpc` allowlist** — mutating tools (`index_repository`, `delete_project`, `index_database`, `index_context`) return **`HTTP 403`** over `/rpc`.
- **Origin / CSRF protection** — foreign `Origin` headers are rejected with **`HTTP 403`**.
- **Strict Content-Security-Policy** (`CBM_UI_CSP_VALUE`) on both `/` and `/workspace/`.

Report security issues via GitHub Issues or see [SECURITY.md](SECURITY.md) for the upstream security model.

---

## Build From Source (Windows / MSYS2 MinGW64)

Prerequisites: MSYS2 MinGW64 (`gcc`, `g++`, `make`, `zlib`), Node.js 20+, and Python 3.

```bash
# 1. Build both frontends
cd graph-ui && npm install && npm run build && cd ..
cd graph-ui-legacy && npm install && npm run build && cd ..

# 2. Embed both UIs into src/ui/embedded_assets.c
CC=gcc python scripts/embed_dual_ui.py graph-ui/dist graph-ui-legacy/dist build/c/embedded

# 3. Compile & link the native static binary with dual UI
make -f Makefile.cbm -f windows.mk CFLAGS_EXTRA="-Wno-error -DCBM_VERSION=\\\"1.0.0\\\"" -j$(nproc) app-with-ui
```

Output: `build/c/application-memory-mcp.exe`.

### Tests

```bash
# End-to-end context memory & orchestrator test (8/8 checks)
gcc -std=c11 -D_DEFAULT_SOURCE -D_GNU_SOURCE -g -O1 \
  -Isrc -Ivendored -Ivendored/yyjson -Ivendored/sqlite3 \
  -o build/c/test-e2e-context \
  tests/test_e2e_context_pipeline.c src/store/history_store.c \
  src/mcp/correction_memory.c src/mcp/orchestrator.c \
  vendored/yyjson/yyjson.c vendored/sqlite3/sqlite3.c -lm -lpthread
./build/c/test-e2e-context.exe
```

---

## Architecture

```
src/
  main.c              Entry point (MCP stdio, CLI, daemon, install/update/config)
  daemon/             Per-account session coordination, IPC, lifecycle
  mcp/                29 MCP tools + context ingestion/correlation/orchestrator
  database/           PostgreSQL, MySQL, SQLite, MongoDB introspectors + ERD generator
  store/              SQLite code/DB graph store + isolated history_store.c
  pipeline/           Multi-pass indexing (AST, Hybrid LSP, docs, ADRs, IaC, HTTP)
  cypher/             Cypher lexer, parser, planner, executor
  ui/                 Loopback HTTP server + dual embedded UI serving (/ and /workspace/)
  foundation/         Cross-platform utilities, mimalloc integration, HTTP client
graph-ui/             CBM Lens frontend (v0.13.0, served at /)
graph-ui-legacy/      Application Memory Workspace frontend (served at /workspace/)
internal/cbm/         Vendored tree-sitter grammars (165 languages) + AST engine
scripts/              Build & dual-UI embedding helpers (embed_dual_ui.py)
```

---

## Attribution & Credits

This project is built on top of **[codebase-memory-mcp](https://github.com/DeusData/codebase-memory-mcp)** by **[DeusData](https://github.com/DeusData)** (and contributors, including `@BernhardJackiewicz` for CBM Lens), licensed under the **[MIT License](LICENSE)**.

- All upstream copyright notices are preserved verbatim in [LICENSE](LICENSE) and [THIRD_PARTY.md](THIRD_PARTY.md) in compliance with the MIT License.
- Upstream base tracked on branch `upgrade/upstream-v0.13.0` from tag `v0.13.0`.
- New full-stack database introspection, engineering context memory pipeline, Dual UI hosting, and Windows packaging extensions are developed in `tajinderdev/application-memory-mcp`.

## License

MIT — see [LICENSE](LICENSE).
