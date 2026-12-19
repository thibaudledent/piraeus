#!/usr/bin/env python3
"""Point OpenHands at Copilot and, if enabled, at the Atlassian connector.

Run by ./factory up. Safe to repeat. Standard library only.
The OpenHands key comes in through OPENHANDS_KEY so it stays out of `ps`.
"""
import json
import os
import urllib.error
import urllib.request

BASE = f"http://127.0.0.1:{os.environ.get('FACTORY_PORT') or 8000}"
PROFILE = "copilot"


def call(method, path, body=None):
    request = urllib.request.Request(
        BASE + path,
        method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={
            "Content-Type": "application/json",
            "X-Session-API-Key": os.environ["OPENHANDS_KEY"],
        },
    )
    # Ignore any proxy settings: this only ever talks to loopback.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise SystemExit(f"OpenHands refused {method} {path}: {error.code} {error.read().decode()[:500]}")


def main():
    profiles = call("GET", "/api/agent-profiles")["profiles"]
    first_time = PROFILE not in {p["name"] for p in profiles}

    call("POST", f"/api/agent-profiles/{PROFILE}", {
        "agent_kind": "acp",
        "acp_server": "custom",
        "acp_command": "copilot --acp --stdio",
        "acp_model": os.environ.get("COPILOT_MODEL_ID") or None,
    })
    if first_time:  # later on, respect whichever agent you picked in the UI
        profiles = call("GET", "/api/agent-profiles")["profiles"]
        profile_id = next(p["id"] for p in profiles if p["name"] == PROFILE)
        call("POST", f"/api/agent-profiles/{profile_id}/activate")
    print("Agent profile 'copilot' is ready.")

    # null removes the entry, so clearing JIRA_URL also unplugs the connector.
    enabled = bool(os.environ.get("JIRA_URL"))
    server = {"url": "http://atlassian:9000/mcp", "transport": "http"} if enabled else None
    call("PATCH", "/api/settings", {"agent_settings_diff": {"mcp_config": {"atlassian": server}}})
    print("Jira/Confluence connector is " + ("ready." if enabled else "off."))


if __name__ == "__main__":
    main()
