#!/usr/bin/env bash
set -euo pipefail

# DevForge Universal Skill Installer (macOS / Linux)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
TARGET="auto"
PROFILE="core"
DRY_RUN=0
SKIP_MCP=0
HOME_DIR="${HOME}"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target) TARGET="$2"; shift 2 ;;
    --profile) PROFILE="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --skip-mcp) SKIP_MCP=1; shift ;;
    --home-override) HOME_DIR="$2"; shift 2 ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

TS="$(date +%Y%m%d_%H%M%S)"
BACKUP_DIR="${HOME_DIR}/.devforge/backups/${TS}"

backup_file() {
  local f="$1"
  [[ -f "$f" ]] || return 0
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DryRun] Would back up: $f"
    return 0
  fi
  mkdir -p "$BACKUP_DIR"
  cp -p "$f" "${BACKUP_DIR}/$(basename "$f").bak"
}

copy_skill() {
  local dest="$1"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DryRun] Would install skill payload to: $dest"
    return 0
  fi
  mkdir -p "$dest"
  cp -f "${ROOT_DIR}/SKILL.md" "${ROOT_DIR}/LICENSE" "${ROOT_DIR}/README.md" "${ROOT_DIR}/CHANGELOG.md" "$dest/"
  rm -rf "${dest}/references" "${dest}/scripts"
  cp -R "${ROOT_DIR}/references" "${dest}/references"
  cp -R "${ROOT_DIR}/scripts" "${dest}/scripts"
  chmod +x "${dest}/scripts/"*.sh "${dest}/scripts/"*.py 2>/dev/null || true
  echo "[OK] Installed unified skill payload at: $dest"
}

echo "DevForge Universal Installer (macOS/Linux)"
echo "=========================================="
for rt in node npm npx python3 uvx git claude; do
  if command -v "$rt" >/dev/null 2>&1; then
    echo "  Runtime $rt: FOUND ($(command -v "$rt"))"
  else
    echo "  Runtime $rt: NOT FOUND"
  fi
done

AGY_ROOT="${HOME_DIR}/.gemini/config"
CLAUDE_ROOT="${HOME_DIR}/.claude"

if [[ "$TARGET" == "auto" ]]; then
  if [[ -d "$AGY_ROOT" && ( -d "$CLAUDE_ROOT" || $(command -v claude >/dev/null 2>&1; echo $?) -eq 0 ) ]]; then
    TARGET="both"
  elif [[ -d "$AGY_ROOT" ]]; then
    TARGET="antigravity"
  else
    TARGET="claude-code"
  fi
fi

if [[ "$TARGET" == "antigravity" || "$TARGET" == "both" ]]; then
  PLUGIN_DIR="${AGY_ROOT}/plugins/devforge"
  copy_skill "${PLUGIN_DIR}/skills/devforge"
  if [[ "$DRY_RUN" -eq 0 ]]; then
    mkdir -p "${PLUGIN_DIR}/rules"
    cp -f "${ROOT_DIR}/integrations/antigravity/plugin.json" "${PLUGIN_DIR}/plugin.json"
    cp -f "${ROOT_DIR}/integrations/antigravity/rules/AGENTS.md" "${PLUGIN_DIR}/rules/AGENTS.md"
  fi
  echo "[OK] Antigravity plugin configured at: ${PLUGIN_DIR}"
fi

if [[ "$TARGET" == "claude-code" || "$TARGET" == "both" ]]; then
  copy_skill "${CLAUDE_ROOT}/skills/devforge"
  CLAUDE_MD="${CLAUDE_ROOT}/CLAUDE.md"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DryRun] Would merge marker block into: ${CLAUDE_MD}"
  else
    mkdir -p "$CLAUDE_ROOT"
    backup_file "$CLAUDE_MD"
    python3 - "$CLAUDE_MD" "${ROOT_DIR}/integrations/claude-code/CLAUDE.md.snippet" <<'PY'
import re, sys
from pathlib import Path
target, snippet_p = Path(sys.argv[1]), Path(sys.argv[2])
snippet = snippet_p.read_text(encoding="utf-8").strip()
existing = target.read_text(encoding="utf-8") if target.exists() else ""
pat = re.compile(r"<!-- DEVFORGE:BEGIN -->.*?<!-- DEVFORGE:END -->", re.S)
if pat.search(existing):
    out = pat.sub(snippet, existing)
elif not existing.strip():
    out = snippet + "\n"
else:
    out = existing.rstrip() + "\n\n" + snippet + "\n"
target.write_text(out, encoding="utf-8")
PY
    echo "[OK] Updated marker block in: ${CLAUDE_MD}"
  fi
fi

if [[ "$SKIP_MCP" -eq 0 ]]; then
  echo "[INFO] For MCP profile '${PROFILE}', see integrations/*/mcp*.profiles.json or run 'claude mcp add-json' / merge ~/.gemini/config/mcp_config.json."
fi
echo "Done. Run ./scripts/doctor.sh to check all 15 integrations."
