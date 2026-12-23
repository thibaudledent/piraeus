#!/usr/bin/env python3
"""Point OpenHands at the AI providers and, if enabled, at the Atlassian connector.

Run by ./factory up. Safe to repeat. Standard library only.
The OpenHands key comes in through OPENHANDS_KEY so it stays out of `ps`.
"""
import json
import os
import urllib.error
import urllib.request

BASE = f"http://127.0.0.1:{os.environ.get('FACTORY_PORT') or 8000}"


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


def save_agent(name, config):
    profiles = call("GET", "/api/agent-profiles")["profiles"]
    first_time = name not in {p["name"] for p in profiles}
    call("POST", f"/api/agent-profiles/{name}", config)
    if first_time:  # later on, respect whichever agent you picked in the UI
        profiles = call("GET", "/api/agent-profiles")["profiles"]
        profile_id = next(p["id"] for p in profiles if p["name"] == name)
        call("POST", f"/api/agent-profiles/{profile_id}/activate")
    print(f"Agent profile '{name}' is ready.")


def main():
    save_agent("copilot", {
        "agent_kind": "acp",
        "acp_server": "custom",
        "acp_command": "copilot --acp --stdio",
        "acp_model": os.environ.get("COPILOT_MODEL_ID") or None,
    })

    # OpenHands' own open-source agent, with Claude as its model.
    key = os.environ.get("ANTHROPIC_API_KEY")
    if key:
        model = "anthropic/" + os.environ["CLAUDE_MODEL_ID"]
        call("POST", "/api/profiles/claude", {"llm": {"model": model, "api_key": key}})
        save_agent("claude", {"agent_kind": "openhands", "llm_profile_ref": "claude"})

    # The same agent served by AWS Bedrock.
    bedrock_key = os.environ.get("AWS_BEARER_TOKEN_BEDROCK")
    if bedrock_key and os.environ.get("BEDROCK_MODEL_ID"):
        model = "bedrock/" + os.environ["BEDROCK_MODEL_ID"]
        call("POST", "/api/profiles/bedrock", {"llm": {"model": model, "api_key": bedrock_key}})
        save_agent("bedrock", {"agent_kind": "openhands", "llm_profile_ref": "bedrock"})

    # Hard limits for every new conversation started from the web page. One that
    # reaches a limit stops with status "error"; its history and cost are kept.
    limits = {
        "max_iterations": int(os.environ.get("TASK_MAX_ITERATIONS") or 100),
        "max_budget_per_run": float(os.environ.get("TASK_MAX_BUDGET_USD") or 8),
    }
    call("PATCH", "/api/settings", {"conversation_settings_diff": limits})
    print(f"Task limits: {limits['max_iterations']} iterations, ${limits['max_budget_per_run']:g}.")

    # null removes the entry, so clearing JIRA_URL also unplugs the connector.
    enabled = bool(os.environ.get("JIRA_URL"))
    server = {"url": "http://atlassian:9000/mcp", "transport": "http"} if enabled else None
    call("PATCH", "/api/settings", {"agent_settings_diff": {"mcp_config": {"atlassian": server}}})
    print("Jira/Confluence connector is " + ("ready." if enabled else "off."))


if __name__ == "__main__":
    main()
