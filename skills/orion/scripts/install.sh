#!/usr/bin/env bash
# Idempotent installer for ORION skills and specialist agents (bash/POSIX).
# Never modifies settings.json or settings.local.json automatically.
set -euo pipefail

SCOPE="global"
TARGET_DIR=""
SOURCE_ROOT=""
DRY_RUN=0
NO_BACKUP=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --scope) SCOPE="$2"; shift 2 ;;
    --target-dir) TARGET_DIR="$2"; shift 2 ;;
    --source-root) SOURCE_ROOT="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --no-backup) NO_BACKUP=1; shift ;;
    -h|--help)
      echo "Usage: $0 [--scope global|project] [--target-dir DIR] [--source-root DIR] [--dry-run] [--no-backup]"
      exit 0
      ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -z "$SOURCE_ROOT" ]]; then
  SOURCE_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
fi

SRC_SKILLS="$SOURCE_ROOT/skills"
SRC_AGENTS="$SOURCE_ROOT/agents"
if [[ ! -d "$SRC_SKILLS" || ! -d "$SRC_AGENTS" ]]; then
  echo "ERROR: SourceRoot '$SOURCE_ROOT' must contain 'skills' and 'agents' directories." >&2
  exit 1
fi

if [[ "$SCOPE" == "global" ]]; then
  DEST_CLAUDE="$HOME/.claude"
elif [[ "$SCOPE" == "project" ]]; then
  if [[ -z "$TARGET_DIR" ]]; then
    echo "ERROR: --target-dir is required when --scope project is used." >&2
    exit 2
  fi
  DEST_CLAUDE="$TARGET_DIR/.claude"
else
  echo "ERROR: --scope must be 'global' or 'project'." >&2
  exit 2
fi

DEST_SKILLS="$DEST_CLAUDE/skills"
DEST_AGENTS="$DEST_CLAUDE/agents"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUP_DIR="$DEST_CLAUDE/backups/orion-install-$STAMP"

echo "ORION Installer (bash)"
echo "  Source : $SOURCE_ROOT"
echo "  Scope  : $SCOPE"
echo "  Target : $DEST_CLAUDE"
echo "  DryRun : $DRY_RUN"

if [[ "$DRY_RUN" -eq 0 ]]; then
  mkdir -p "$DEST_SKILLS" "$DEST_AGENTS"
fi

copy_skill() {
  local src="$1" name dst bak
  name="$(basename "$src")"
  dst="$DEST_SKILLS/$name"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    [[ -e "$dst" ]] && echo "  [UPDATE] $dst" || echo "  [INSTALL] $dst"
    return
  fi
  if [[ -e "$dst" && "$NO_BACKUP" -eq 0 ]]; then
    bak="$BACKUP_DIR/skills/$name"
    mkdir -p "$(dirname "$bak")"
    cp -r "$dst" "$bak"
  fi
  mkdir -p "$dst"
  (cd "$src" && tar --exclude='.git' --exclude='__pycache__' -cf - .) | (cd "$dst" && tar -xf -)
}

copy_agent() {
  local src="$1" name dst bak
  name="$(basename "$src")"
  dst="$DEST_AGENTS/$name"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    [[ -e "$dst" ]] && echo "  [UPDATE] $dst" || echo "  [INSTALL] $dst"
    return
  fi
  if [[ -e "$dst" && "$NO_BACKUP" -eq 0 ]]; then
    bak="$BACKUP_DIR/agents/$name"
    mkdir -p "$(dirname "$bak")"
    cp "$dst" "$bak"
  fi
  cp "$src" "$dst"
}

for d in "$SRC_SKILLS"/*/; do
  [[ -f "$d/SKILL.md" ]] && copy_skill "${d%/}"
done

for f in "$SRC_AGENTS"/*.md; do
  [[ -f "$f" ]] && copy_agent "$f"
done

echo ""
if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "Dry run complete. No files were written."
else
  echo "Install complete."
  [[ "$NO_BACKUP" -eq 0 && -d "$BACKUP_DIR" ]] && echo "Backup saved at: $BACKUP_DIR"
  echo "Note: settings.json was NOT modified."
  echo "Verify: python \"$DEST_SKILLS/orion/scripts/orion-selfcheck.py\""
fi
