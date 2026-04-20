import logging
import os
from typing import Any

import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP("TestRail MCP Server", json_response=True)


def _required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def _build_case_url(base_url: str, case_id: int) -> str:
    normalized = base_url.rstrip("/")
    return f"{normalized}/index.php?/api/v2/get_case/{case_id}"


def _build_add_case_url(base_url: str, section_id: int) -> str:
    normalized = base_url.rstrip("/")
    return f"{normalized}/index.php?/api/v2/add_case/{section_id}"


def _validate_steps(steps: list[dict[str, str]]) -> str | None:
    if not isinstance(steps, list):
        return "custom_steps_separated must be an array"
    for idx, step in enumerate(steps, start=1):
        if not isinstance(step, dict):
            return f"Step #{idx} must be an object"
        if not str(step.get("content", "")).strip():
            return f"Step #{idx} must contain non-empty content"
        if not str(step.get("expected", "")).strip():
            return f"Step #{idx} must contain non-empty expected"
    return None


@mcp.tool()
def get_test_case_by_id(case_id: int) -> dict[str, Any]:
    """Get a TestRail test case by its numeric ID."""
    if case_id <= 0:
        return {"ok": False, "error": "case_id must be a positive integer"}

    try:
        base_url = _required_env("TESTRAIL_BASE_URL")
        username = _required_env("TESTRAIL_USERNAME")
        password = _required_env("TESTRAIL_PASSWORD")
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}

    url = _build_case_url(base_url, case_id)

    try:
        with httpx.Client(timeout=20.0) as client:
            response = client.get(url, auth=(username, password))
    except httpx.RequestError as exc:
        logger.exception("Network error while calling TestRail API")
        return {"ok": False, "error": f"Network error while calling TestRail API: {exc}"}

    if response.status_code == 401:
        return {"ok": False, "error": "Unauthorized (401): check TESTRAIL_USERNAME/TESTRAIL_PASSWORD"}
    if response.status_code == 404:
        return {"ok": False, "error": f"Not found (404): case_id={case_id} does not exist"}
    if response.status_code >= 400:
        return {
            "ok": False,
            "error": f"TestRail API error: HTTP {response.status_code}",
            "details": response.text[:500],
        }

    try:
        payload = response.json()
    except ValueError:
        return {"ok": False, "error": "TestRail API returned non-JSON response"}

    return {
        "ok": True,
        "case_id": payload.get("id"),
        "title": payload.get("title"),
        "section_id": payload.get("section_id"),
        "suite_id": payload.get("suite_id"),
        "priority_id": payload.get("priority_id"),
        "type_id": payload.get("type_id"),
        "is_automated": payload.get("custom_automation_type") is not None,
        "raw": payload,
    }


@mcp.tool()
def add_test_case(
    section_id: int,
    title: str,
    template_id: int = 2,
    type_id: int = 1,
    priority_id: int = 1,
    estimate: str = "3m",
    refs: str = "",
    custom_preconds: str = "",
    custom_steps_separated: list[dict[str, str]] | None = None,
) -> dict[str, Any]:
    """Create a TestRail test case in a section using add_case/{section_id}."""
    if section_id <= 0:
        return {"ok": False, "error": "section_id must be a positive integer"}
    if not title.strip():
        return {"ok": False, "error": "title must be a non-empty string"}

    steps = custom_steps_separated or []
    steps_error = _validate_steps(steps)
    if steps_error:
        return {"ok": False, "error": steps_error}

    try:
        base_url = _required_env("TESTRAIL_BASE_URL")
        username = _required_env("TESTRAIL_USERNAME")
        password = _required_env("TESTRAIL_PASSWORD")
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}

    payload: dict[str, Any] = {
        "title": title,
        "template_id": template_id,
        "type_id": type_id,
        "priority_id": priority_id,
        "estimate": estimate,
        "refs": refs,
        "custom_preconds": custom_preconds,
        "custom_steps_separated": steps,
    }
    url = _build_add_case_url(base_url, section_id)

    try:
        with httpx.Client(timeout=20.0) as client:
            response = client.post(url, auth=(username, password), json=payload)
    except httpx.RequestError as exc:
        logger.exception("Network error while calling TestRail API")
        return {"ok": False, "error": f"Network error while calling TestRail API: {exc}"}

    if response.status_code == 401:
        return {"ok": False, "error": "Unauthorized (401): check TESTRAIL_USERNAME/TESTRAIL_PASSWORD"}
    if response.status_code == 404:
        return {"ok": False, "error": f"Not found (404): section_id={section_id} does not exist"}
    if response.status_code == 400:
        return {
            "ok": False,
            "error": "Bad request (400): payload validation failed on TestRail side",
            "details": response.text[:500],
        }
    if response.status_code >= 400:
        return {
            "ok": False,
            "error": f"TestRail API error: HTTP {response.status_code}",
            "details": response.text[:500],
        }

    try:
        body = response.json()
    except ValueError:
        return {"ok": False, "error": "TestRail API returned non-JSON response"}

    return {
        "ok": True,
        "case_id": body.get("id"),
        "title": body.get("title"),
        "section_id": body.get("section_id"),
        "suite_id": body.get("suite_id"),
        "raw": body,
    }


if __name__ == "__main__":
    mcp.run("stdio")
