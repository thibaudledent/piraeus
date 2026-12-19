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
  set_secret() {
    # The value arrives on stdin, so it never appears in the process list.
    printf '%s' "$2" | python3 -c '
import pathlib, sys
env = pathlib.Path(".env")
name, value = sys.argv[1], sys.stdin.read().strip()
env.write_text(env.read_text().replace(f"{name}=\n", f"{name}={value}\n", 1))' "$1"
  }
  read -r -s -p "Paste your Copilot token (hidden; Enter to skip for now): " token || token=
  echo
  if [ -n "$token" ]; then
    set_secret COPILOT_GITHUB_TOKEN "$token"
  else
    read -r -s -p "Paste your Anthropic API key (hidden; Enter to skip for now): " key || key=
    echo
    if [ -n "$key" ]; then set_secret ANTHROPIC_API_KEY "$key"; fi
  fi
fi
chmod 600 .env

echo "==> Factory (the first start downloads several GB)"
./factory up
