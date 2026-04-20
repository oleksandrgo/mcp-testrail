# MCP TestRail Server (v2)

Minimal MCP server on Python SDK with tools:
- `get_test_case_by_id(case_id: int)` -> calls TestRail `get_case/{case_id}`.
- `add_test_case(section_id: int, ...)` -> calls TestRail `add_case/{section_id}`.

Пошаговый конспект на русском (установка, `.env`, Cursor, Inspector, типичные ошибки): [docs/KONSPECT_MCP_TESTRAIL.md](docs/KONSPECT_MCP_TESTRAIL.md).

## Requirements

- Python 3.14+
- `uv` (runs the MCP server and resolves dependencies from this repo)
- **MCP Inspector** (optional, for debugging tools in a browser) is a separate Node.js app; use `npx @modelcontextprotocol/inspector` when you need that UI. It does not replace `uv` for your server code.

## Install dependencies

```powershell
uv sync
```

## Environment variables

Required for tool calls that hit TestRail:

- `TESTRAIL_BASE_URL` (example: `https://yourcompany.testrail.io/`)
- `TESTRAIL_USERNAME`
- `TESTRAIL_PASSWORD`

### Option A: `.env` file (no PowerShell `$env:`)

1. Copy [`.env.example`](.env.example) to `.env` in the repo root (`.env` is gitignored).
2. Fill in real values.

Run the server with `uv` loading that file:

```powershell
cd D:/course_AI_in_QA/mcp-testrail
uv run --env-file .env python server.py
```

The server also calls `load_dotenv()` on startup, so a `.env` next to `server.py` is picked up when you run `python server.py` without `--env-file` (values already set in the shell still win over `.env`).

### Option B: MCP client `env` block

You can still pass variables in Cursor / `mcp.json` instead of or on top of `.env`.

## Run via stdio

```powershell
cd D:/course_AI_in_QA/mcp-testrail
uv run --env-file .env python server.py
```

Same idea with explicit project path:

```powershell
uv run --project D:/course_AI_in_QA/mcp-testrail --env-file D:/course_AI_in_QA/mcp-testrail/.env python D:/course_AI_in_QA/mcp-testrail/server.py
```

## MCP Inspector (debug UI)

Requires Node.js **^22.7.5** for `npx` (older Node may print `EBADENGINE` and fail to connect). Inspector spawns your stdio server; keep secrets in `.env` and pass `--env-file` to `uv`:

```powershell
cd D:/course_AI_in_QA/mcp-testrail
npx -y @modelcontextprotocol/inspector uv --directory D:/course_AI_in_QA/mcp-testrail run --env-file .env python server.py
```

Open the UI at [http://localhost:6274](http://localhost:6274) (proxy on port **6277**). Use the printed session token if prompted.

Quick CLI check (no browser):

```powershell
npx -y @modelcontextprotocol/inspector --cli uv --directory D:/course_AI_in_QA/mcp-testrail run --env-file .env python server.py --method tools/list
```

Optional: run Inspector in Docker with `ghcr.io/modelcontextprotocol/inspector:latest` (see upstream README); you still need a way to run this Python server (e.g. `uv` on the host).

## Example MCP client config

**Using `.env` via `uv` (no duplicated secrets in JSON):**

```json
{
  "mcpServers": {
    "testrail": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "D:/course_AI_in_QA/mcp-testrail",
        "--env-file",
        "D:/course_AI_in_QA/mcp-testrail/.env",
        "python",
        "server.py"
      ]
    }
  }
}
```

**Using inline `env` instead:**

```json
{
  "mcpServers": {
    "testrail": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "D:/course_AI_in_QA/mcp-testrail",
        "python",
        "server.py"
      ],
      "env": {
        "TESTRAIL_BASE_URL": "https://yourcompany.testrail.io/",
        "TESTRAIL_USERNAME": "you@example.com",
        "TESTRAIL_PASSWORD": "your-password"
      }
    }
  }
}
```

## Example add_test_case tool call payload

`section_id` is passed in URL (`add_case/{section_id}`), other fields go to request body.

```json
{
  "section_id": 43,
  "title": "My test case (steps)",
  "template_id": 2,
  "type_id": 1,
  "priority_id": 1,
  "estimate": "3m",
  "refs": "TR-1, TR-2",
  "custom_preconds": "My preconditions",
  "custom_steps_separated": [
    {
      "content": "Step 1",
      "expected": "Expected Result 1"
    },
    {
      "content": "Step 2",
      "expected": "Expected Result 2"
    }
  ]
}
```
