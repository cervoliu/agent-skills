#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"
MANIFEST_FILE="${1:-$SCRIPT_DIR/skills-manifest.txt}"

if [[ ! -f "$MANIFEST_FILE" ]]; then
  echo "Manifest not found locally, fetching from cervoliu/agent-skills..."
  MANIFEST_CONTENT="$(curl -fsSL https://raw.githubusercontent.com/cervoliu/agent-skills/main/skills-manifest.txt)"
else
  MANIFEST_CONTENT="$(cat "$MANIFEST_FILE")"
fi

echo "=== Installing curated Agent Skills globally via npx skills ==="

# Read from FD 3 so npx commands inside the loop cannot consume stdin
while IFS= read -r line <&3 || [[ -n "$line" ]]; do
  # Strip comments and leading/trailing whitespace
  line="${line%%#*}"
  line="$(echo "$line" | xargs)"
  [[ -z "$line" ]] && continue

  read -r repo skills <<< "$line"
  if [[ -n "${skills:-}" ]]; then
    echo "-> Installing from $repo: $skills"
    # shellcheck disable=SC2086
    npx --yes skills add "$repo" --skill $skills -g -y </dev/null
  else
    echo "-> Installing all skills from $repo"
    npx --yes skills add "$repo" -g -y </dev/null
  fi
done 3<<< "$MANIFEST_CONTENT"

echo "=== All curated Agent Skills installed successfully! ==="
