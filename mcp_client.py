"""Zero-dependency HTTP client for SaaSCity's keyless MCP server (https://saascity.io/api/mcp)."""

import json
import urllib.error
import urllib.request

MCP_PROTOCOL_VERSION = "2025-11-25"
VERSION = "1.0.0"


class SaaSCityMCPError(Exception):
    """Raised when a SaaSCity MCP HTTP or JSON-RPC call fails."""


def call_mcp_tool(base_url, tool_name, arguments=None, timeout=30):
    endpoint = base_url.rstrip("/") + "/api/mcp"
    payload = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments or {},
        },
    }).encode("utf-8")

    req = urllib.request.Request(
        endpoint,
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "MCP-Protocol-Version": MCP_PROTOCOL_VERSION,
            "User-Agent": "saascity-sublime/{} (+https://saascity.io/mcp)".format(VERSION),
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SaaSCityMCPError("HTTP {}: {}".format(exc.code, body.strip())) from exc
    except urllib.error.URLError as exc:
        raise SaaSCityMCPError("Network error: {}".format(exc.reason)) from exc

    try:
        parsed = json.loads(raw)
    except ValueError as exc:
        raise SaaSCityMCPError("Invalid JSON from {}".format(endpoint)) from exc

    if "error" in parsed and parsed["error"]:
        err = parsed["error"]
        raise SaaSCityMCPError("MCP error [{}]: {}".format(err.get("code"), err.get("message")))

    result = parsed.get("result") or {}
    texts = [
        item.get("text", "")
        for item in (result.get("content") or [])
        if isinstance(item, dict) and item.get("type") == "text"
    ]
    joined = "\n".join(t for t in texts if t)
    if result.get("isError"):
        raise SaaSCityMCPError(joined or "MCP tool returned an error")

    return {
        "text": joined,
        "structured": result.get("structuredContent"),
    }


def format_readiness_report(structured, fallback_text=""):
    if not isinstance(structured, dict) or not isinstance(structured.get("checks"), list):
        return fallback_text or "No report returned."

    lines = [
        "# SaaSCity Launch Readiness Audit",
        "",
        "- URL: {}".format(structured.get("finalUrl") or structured.get("url") or ""),
        "- Score: {}/100 ({})".format(structured.get("score", 0), structured.get("verdict", "unknown")),
        "- HTTP Status: {} ({} ms)".format(
            structured.get("httpStatus", "?"),
            structured.get("responseMs", "?"),
        ),
        "",
        "## Checks",
        "",
    ]
    for check in structured["checks"]:
        status = str(check.get("status", "")).upper()
        label = check.get("label", "")
        detail = check.get("detail", "")
        lines.append("- [{}] {}: {}".format(status, label, detail))

    lines.extend([
        "",
        "Docs & full interactive tools: https://saascity.io/free-tools",
    ])
    return "\n".join(lines)
