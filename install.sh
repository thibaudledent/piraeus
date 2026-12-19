#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"

die() { echo "install: $*" >&2; exit 1; }

[ "$(id -u)" -ne 0 ] || die "run this as your normal user, not root. It asks for sudo when needed."

echo "==> System packages"
packages=(git curl ca-certificates python3)
if ! command -v docker >/dev/null; then packages+=(docker.io); fi
if ! docker compose version >/dev/null 2>&1; then packages+=(docker-compose-v2); fi
if ! docker buildx version >/dev/null 2>&1; then packages+=(docker-buildx); fi
sudo apt-get update -q
sudo apt-get install -y -q "${packages[@]}"
if [ -d /run/systemd/system ]; then sudo systemctl enable --now docker; fi

echo "==> Settings"
if [ ! -f .env ]; then
  (umask 077; cp .env.example .env)
  read -r -s -p "Paste your Copilot token (hidden; Enter to skip for now): " token || token=
  echo
  if [ -n "$token" ]; then
    # The token arrives on stdin, so it never appears in the process list.
    printf '%s' "$token" | python3 -c '
import pathlib, sys
env = pathlib.Path(".env")
token = sys.stdin.read().strip()
env.write_text(env.read_text().replace("COPILOT_GITHUB_TOKEN=\n", f"COPILOT_GITHUB_TOKEN={token}\n", 1))'
  fi
fi
chmod 600 .env

echo "==> Factory (the first start downloads several GB)"
./factory up
