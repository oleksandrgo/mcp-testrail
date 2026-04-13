# MCP TestRail Server (v2)

Minimal MCP server on Python SDK with tools:
- `get_test_case_by_id(case_id: int)` -> calls TestRail `get_case/{case_id}`.
- `add_test_case(section_id: int, ...)` -> calls TestRail `add_case/{section_id}`.

## Requirements

- Python 3.14+
- `uv`

## Install dependencies

```powershell
uv sync
```

## Environment variables

Set these values in MCP client configuration (or shell env):

- `TESTRAIL_BASE_URL` (example: `https://yourcompany.testrail.io`)
- `TESTRAIL_USERNAME`
- `TESTRAIL_PASSWORD`

## Run via stdio

```powershell
uv run --project D:/course_AI_in_QA/mcp-testrail python D:/course_AI_in_QA/mcp-testrail/server.py
```

## Example MCP client config

```json
{
  "mcpServers": {
    "testrail": {
      "command": "uv",
      "args": [
        "run",
        "--project",
        "D:/course_AI_in_QA/mcp-testrail",
        "python",
        "D:/course_AI_in_QA/mcp-testrail/server.py"
      ],
      "env": {
        "TESTRAIL_BASE_URL": "https://yourcompany.testrail.io",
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
