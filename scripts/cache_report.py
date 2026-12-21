#!/usr/bin/env python3
"""Show prompt-cache use per model call, for one conversation. Read only.

Run by ./factory cache [conversation-id], inside the container. Default: the newest.
Prints token counts only, never prompts or keys. Standard library only.
"""
import json
import sys
from pathlib import Path

ROOT = Path.home() / ".openhands/agent-canvas/conversations"
# USD per 1M tokens on Bedrock EU: input, 5-minute cache write, cache read, output.
PRICES = {"sonnet-5-5": (2.20, 2.75, 0.11, 11.0), "opus-5-5": (4.40, 5.50, 0.22, 22.0)}


def main():
    wanted = sys.argv[1].replace("-", "") if len(sys.argv) > 1 else "*"
    files = sorted(ROOT.glob(f"{wanted}/base_state.json"), key=lambda f: f.stat().st_mtime)
    if not files:
        raise SystemExit("No such conversation.")
    print("Conversation", files[-1].parent.name)
    stats = json.loads(files[-1].read_text())["stats"]["usage_to_metrics"]
    print(f"{'used by':<22}{'model':<12}{'read':>10}{'write':>10}{'uncached':>10}{'output':>8}")
    total, cost, plain = [0, 0, 0], 0.0, 0.0
    for name, metrics in stats.items():
        for call in metrics["token_usages"]:
            read, write = call["cache_read_tokens"], call["cache_write_tokens"]
            # OpenHands counts cached tokens inside prompt_tokens.
            fresh, out = call["prompt_tokens"] - read - write, call["completion_tokens"]
            model = next((m for m in PRICES if m in call["model"]), None)
            if model is None:
                raise SystemExit(f"No price for {call['model']}; add it to PRICES.")
            print(f"{name:<22}{model:<12}{read:>10}{write:>10}{fresh:>10}{out:>8}")
            p_in, p_write, p_read, p_out = PRICES[model]
            cost += (fresh * p_in + write * p_write + read * p_read + out * p_out) / 1e6
            plain += ((fresh + write + read) * p_in + out * p_out) / 1e6
            total = [a + b for a, b in zip(total, (read, write, fresh))]
    if not sum(total):
        raise SystemExit("No model calls recorded yet.")
    print(f"Hit rate {total[0] / sum(total):.1%} (reads / all input).")
    print(f"Cost ${cost:.4f} with caching, ${plain:.4f} without.")


if __name__ == "__main__":
    main()
