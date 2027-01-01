#!/usr/bin/env bash
# Sync domains/*/core/* and domains/*/specialized/* into ~/.gemini/skills/
# Skipping domains/_template/.
#
# Usage:
#   ./scripts/sync_to_local_skills.sh --dry-run
#   ./scripts/sync_to_local_skills.sh --domain video
#   ./scripts/sync_to_local_skills.sh --domain reverse-engineering --dry-run
#   ./scripts/sync_to_local_skills.sh
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET_DIR="${HOME}/.gemini/skills"
DRY_RUN=0
FILTER_DOMAIN=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --domain)
      FILTER_DOMAIN="${2:-}"
      shift 2
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "[DRY RUN] Target: $TARGET_DIR"
fi

mkdir -p "$TARGET_DIR"
COUNT=0

for domain_path in "$REPO_ROOT"/domains/*; do
  [[ -d "$domain_path" ]] || continue
  domain_name="$(basename "$domain_path")"
  [[ "$domain_name" == "_template" ]] && continue
  if [[ -n "$FILTER_DOMAIN" && "$domain_name" != "$FILTER_DOMAIN" ]]; then
    continue
  fi

  for group in core specialized; do
    group_dir="$domain_path/$group"
    [[ -d "$group_dir" ]] || continue
    for skill_path in "$group_dir"/*; do
      [[ -d "$skill_path" ]] || continue
      [[ -f "$skill_path/SKILL.md" ]] || continue
      skill_name="$(basename "$skill_path")"
      dest="$TARGET_DIR/$skill_name"
      COUNT=$((COUNT + 1))

      if [[ "$DRY_RUN" -eq 1 ]]; then
        if [[ -d "$dest" ]]; then
          echo "  DIFF domains/$domain_name/$group/$skill_name -> $dest"
          diff -rq --exclude='__pycache__' --exclude='*.pyc' "$skill_path" "$dest" || true
        else
          echo "  ADD  domains/$domain_name/$group/$skill_name -> $dest"
        fi
      else
        rm -rf "$dest"
        cp -a "$skill_path" "$dest"
        find "$dest" -name '__pycache__' -exec rm -rf {} +
        find "$dest" -name '*.pyc' -delete
        echo "  SYNCED domains/$domain_name/$group/$skill_name -> $dest"
      fi
    done
  done
done

echo "Done ($COUNT skill(s) scanned)."
