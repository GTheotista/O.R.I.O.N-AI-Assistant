#!/usr/bin/env bash
# Idempotent installer for ORION skills and specialist agents (bash/POSIX).
# Never modifies settings.json or settings.local.json automatically.
#
# When ORION is already installed at the target, the installer checks GitHub for
# a newer release and asks whether to update. Answering "no" cancels the whole
# installation (exit code 2). In a non-interactive session no question is asked
# and the local source is installed, exactly as before.
set -euo pipefail

SCOPE="global"
TARGET_DIR=""
SOURCE_ROOT=""
PACKAGE_REPO=""
DRY_RUN=0
NO_BACKUP=0
UPDATE=0
NO_UPDATE=0
DEFAULT_PACKAGE_REPO="GTheotista/ORION-AI-Assistant"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --scope) SCOPE="$2"; shift 2 ;;
    --target-dir) TARGET_DIR="$2"; shift 2 ;;
    --source-root) SOURCE_ROOT="$2"; shift 2 ;;
    --package-repo) PACKAGE_REPO="$2"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    --no-backup) NO_BACKUP=1; shift ;;
    --update) UPDATE=1; shift ;;
    --no-update) NO_UPDATE=1; shift ;;
    -h|--help)
      echo "Usage: $0 [--scope global|project] [--target-dir DIR] [--source-root DIR] [--package-repo OWNER/REPO] [--dry-run] [--no-backup] [--update] [--no-update]"
      exit 0
      ;;
    *) echo "Unknown argument: $1" >&2; exit 1 ;;
  esac
done

if [[ "$UPDATE" -eq 1 && "$NO_UPDATE" -eq 1 ]]; then
  echo "ERROR: --update and --no-update are mutually exclusive." >&2
  exit 1
fi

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
    exit 1
  fi
  DEST_CLAUDE="$TARGET_DIR/.claude"
else
  echo "ERROR: --scope must be 'global' or 'project'." >&2
  exit 1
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

# ---------------------------------------------------------------- helpers --

get_orion_version() {
  local file="$1" text
  [[ -f "$file" ]] || return 0
  text="$(cat "$file")"
  if [[ "$text" =~ release[[:space:]]+\*\*v([0-9]+(\.[0-9]+)*)\*\* ]]; then
    echo "${BASH_REMATCH[1]}"
  fi
}

version_gt() {
  local left="$1" right="$2"
  [[ -n "$left" && -n "$right" ]] || return 1
  awk -v l="$left" -v r="$right" 'BEGIN {
    split(l, L, "."); split(r, R, ".");
    n = (length(L) > length(R) ? length(L) : length(R));
    for (i = 1; i <= n; i++) {
      a = (i in L ? L[i] + 0 : 0); b = (i in R ? R[i] + 0 : 0);
      if (a > b) { print "gt"; exit }
      if (a < b) { print "lt"; exit }
    }
    print "eq";
  }' | grep -q '^gt$'
}

package_repo_slug() {
  local url=""
  if [[ -n "$PACKAGE_REPO" ]]; then
    echo "$PACKAGE_REPO"
    return 0
  fi
  if command -v git >/dev/null 2>&1; then
    # Parsed for owner/repo only; the remote URL is never printed because it
    # may carry embedded credentials.
    url="$(git -C "$SOURCE_ROOT" remote get-url origin 2>/dev/null | head -n1 || true)"
  fi
  url="${url%/}"
  url="${url%.git}"
  if [[ "$url" =~ github\.com[:/]([^/[:space:]]+/[^/[:space:]]+)[[:space:]]*$ ]]; then
    echo "${BASH_REMATCH[1]}"
  else
    echo "$DEFAULT_PACKAGE_REPO"
  fi
}

remote_version() {
  local slug="$1" text=""
  if ! command -v curl >/dev/null 2>&1; then
    echo "  [WARN] curl tidak tersedia; versi GitHub tidak dapat dicek." >&2
    return 0
  fi
  if ! text="$(curl -fsSL --max-time 30 "https://raw.githubusercontent.com/$slug/main/skills/orion/SKILL.md" 2>/dev/null)"; then
    echo "  [WARN] Gagal menghubungi GitHub: tidak dapat membaca SKILL.md remote." >&2
    return 0
  fi
  if [[ "$text" =~ release[[:space:]]+\*\*v([0-9]+(\.[0-9]+)*)\*\* ]]; then
    echo "${BASH_REMATCH[1]}"
  fi
}

download_package() {
  local slug="$1" workdir="$2" root=""
  if ! command -v curl >/dev/null 2>&1; then
    echo "  [WARN] curl tidak tersedia; paket GitHub tidak dapat diunduh." >&2
    return 1
  fi
  mkdir -p "$workdir"
  echo "  [WARN] Remote archive dari branch 'main' belum diverifikasi checksum/signature (audit AUD-03)." >&2
  echo "         Untuk keamanan supply-chain penuh, lebih disarankan memakai 'git pull --ff-only' atau release tag terverifikasi." >&2
  if ! curl -fsSL --max-time 180 "https://api.github.com/repos/$slug/tarball/main" -o "$workdir/orion-package.tar.gz"; then
    echo "  [WARN] Package GitHub gagal diunduh." >&2
    return 1
  fi
  mkdir -p "$workdir/orion-package"
  if ! tar -xzf "$workdir/orion-package.tar.gz" -C "$workdir/orion-package"; then
    echo "  [WARN] Ekstraksi package GitHub gagal." >&2
    return 1
  fi
  root="$(find "$workdir/orion-package" -mindepth 1 -maxdepth 1 -type d | head -n1)"
  [[ -n "$root" ]] || return 1
  echo "$root"
}

ask_yes_no() {
  local question="$1" default="$2" hint answer
  if [[ "$default" == "y" ]]; then hint="Y/n"; else hint="y/N"; fi
  if [[ ! -t 0 ]]; then
    [[ "$default" == "y" ]] && return 0 || return 1
  fi
  while true; do
    read -r -p "$question [$hint] " answer || answer=""
    if [[ -z "$answer" ]]; then
      [[ "$default" == "y" ]] && return 0 || return 1
    fi
    case "$answer" in
      [Yy]|[Yy][Aa]|[Yy][Ee][Ss]) return 0 ;;
      [Nn]|[Nn][Oo]|[Tt][Ii][Dd][Aa][K]) return 1 ;;
      *) echo "  Mohon jawab 'y' atau 'n'." ;;
    esac
  done
}

# ------------------------------------------------------------ update flow --

INSTALLED_SKILL_MD="$DEST_SKILLS/orion/SKILL.md"
INSTALLED_VERSION=""
if [[ -f "$INSTALLED_SKILL_MD" ]]; then
  INSTALLED_VERSION="$(get_orion_version "$INSTALLED_SKILL_MD")"
fi

INTERACTIVE=0
[[ -t 0 ]] && INTERACTIVE=1
INSTALL_FROM_REMOTE=0
REMOTE_VERSION=""
REPO_SLUG="$(package_repo_slug)"
WORK_DIR=""

if [[ -n "$INSTALLED_VERSION" ]]; then
  echo "  Existing : ORION v$INSTALLED_VERSION sudah terpasang di $DEST_SKILLS"
  if [[ "$UPDATE" -eq 1 ]]; then
    INSTALL_FROM_REMOTE=1
    echo "  [UPDATE] --update dipakai: paket terbaru dari GitHub ($REPO_SLUG)."
  elif [[ "$NO_UPDATE" -eq 1 ]]; then
    echo "  [SKIP] --no-update dipakai: paket dari sumber lokal, tanpa pembaruan."
  else
    REMOTE_VERSION="$(remote_version "$REPO_SLUG")"
    if [[ -n "$REMOTE_VERSION" ]] && version_gt "$REMOTE_VERSION" "$INSTALLED_VERSION"; then
      if [[ "$INTERACTIVE" -eq 1 ]]; then
        question="ORION v$INSTALLED_VERSION sudah terpasang. Update ke v$REMOTE_VERSION dari GitHub ($REPO_SLUG)?"
        if ! ask_yes_no "$question" "y"; then
          echo "  Instalasi dibatalkan (update tidak dipilih). Exit code 2."
          exit 2
        fi
        INSTALL_FROM_REMOTE=1
      else
        echo "  [INFO] v$REMOTE_VERSION tersedia di GitHub. Mode non-interaktif: install dari sumber lokal."
        echo "         Jalankan interaktif atau dengan --update untuk menerapkan versi itu."
      fi
    elif [[ -n "$REMOTE_VERSION" ]]; then
      echo "  [INFO] GitHub v$REMOTE_VERSION - tidak lebih baru dari v$INSTALLED_VERSION."
    else
      echo "  [INFO] Versi GitHub tidak dapat dicek; install dari sumber lokal."
    fi
  fi
elif [[ "$UPDATE" -eq 1 ]]; then
  INSTALL_FROM_REMOTE=1
  echo "  [UPDATE] --update dipakai: paket terbaru dari GitHub ($REPO_SLUG)."
fi

if [[ "$INSTALL_FROM_REMOTE" -eq 1 ]]; then
  REMOTE_VERSION="$(remote_version "$REPO_SLUG")"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "  [DRY-RUN] Akan mengunduh paket GitHub v$REMOTE_VERSION dan instal dari sana."
  else
    WORK_DIR="$(mktemp -d "${TMPDIR:-/tmp}/orion-install-XXXXXX")"
    if PKG_ROOT="$(download_package "$REPO_SLUG" "$WORK_DIR")"; then
      SOURCE_ROOT="$PKG_ROOT"
      SRC_SKILLS="$PKG_ROOT/skills"
      SRC_AGENTS="$PKG_ROOT/agents"
      echo "  [OK] Paket GitHub v$REMOTE_VERSION diunduh: $PKG_ROOT"
    else
      echo "  [WARN] Fallback ke sumber lokal: $SOURCE_ROOT"
      INSTALL_FROM_REMOTE=0
    fi
  fi
fi

# --------------------------------------------------------------- install --

skill_count=0
agent_count=0
for d in "$SRC_SKILLS"/*/; do
  [[ -f "$d/SKILL.md" ]] && skill_count=$((skill_count + 1))
done
for f in "$SRC_AGENTS"/*.md; do
  [[ -f "$f" ]] && agent_count=$((agent_count + 1))
done

echo "  Found  : $skill_count skills, $agent_count agents"

if [[ "$DRY_RUN" -eq 0 ]]; then
  mkdir -p "$DEST_SKILLS" "$DEST_AGENTS"
fi

copy_skill() {
  local src="$1" name dst bak
  name="$(basename "$src")"
  dst="$DEST_SKILLS/$name"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    if [[ -e "$dst" ]]; then
      echo "  [UPDATE] $dst"
      while IFS= read -r rel; do
        [[ -z "$rel" ]] && continue
        case "$rel" in
          .git/*|*/.git/*|__pycache__/*|*/__pycache__/*|*.pyc|*.log|.DS_Store|*/.DS_Store|Thumbs.db|*/Thumbs.db) continue ;;
        esac
        if [[ ! -e "$src/$rel" ]]; then
          echo "  [PRUNE] $dst/$rel"
        fi
      done < <(cd "$dst" && find . -type f | sed 's|^\./||')
    else
      echo "  [INSTALL] $dst"
    fi
    return
  fi
  if [[ -e "$dst" && "$NO_BACKUP" -eq 0 ]]; then
    bak="$BACKUP_DIR/skills/$name"
    mkdir -p "$(dirname "$bak")"
    cp -r "$dst" "$bak"
  fi
  mkdir -p "$dst"
  (cd "$src" && tar --exclude='.git' --exclude='__pycache__' -cf - .) | (cd "$dst" && tar -xf -)
  # SR-13j (scoped): prune stale files ONLY inside this ORION-owned skill directory.
  while IFS= read -r rel; do
    [[ -z "$rel" ]] && continue
    case "$rel" in
      .git/*|*/.git/*|__pycache__/*|*/__pycache__/*|*.pyc|*.log|.DS_Store|*/.DS_Store|Thumbs.db|*/Thumbs.db) continue ;;
    esac
    if [[ ! -e "$src/$rel" ]]; then
      rm -f "$dst/$rel"
      echo "  [PRUNED] $dst/$rel"
    fi
  done < <(cd "$dst" && find . -type f | sed 's|^\./||')
  find "$dst" -type d -empty -delete 2>/dev/null || true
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

rollback_from_backup() {
  if [[ "$DRY_RUN" -eq 0 && "$NO_BACKUP" -eq 0 && -d "$BACKUP_DIR" ]]; then
    echo "  [ROLLBACK] Copy gagal; memulihkan dari backup $BACKUP_DIR ..." >&2
    if [[ -d "$BACKUP_DIR/skills" ]]; then
      for b in "$BACKUP_DIR/skills"/*/; do
        [[ -d "$b" ]] || continue
        local name
        name="$(basename "$b")"
        mkdir -p "$DEST_SKILLS/$name"
        cp -r "$b/." "$DEST_SKILLS/$name/"
      done
    fi
    if [[ -d "$BACKUP_DIR/agents" ]]; then
      for b in "$BACKUP_DIR/agents"/*.md; do
        [[ -f "$b" ]] || continue
        cp "$b" "$DEST_AGENTS/"
      done
    fi
    echo "  [ROLLBACK] Pemulihan selesai." >&2
  fi
}

skill_count=0
agent_count=0
if ! {
  for d in "$SRC_SKILLS"/*/; do
    [[ -f "$d/SKILL.md" ]] && copy_skill "${d%/}"
  done
  for f in "$SRC_AGENTS"/*.md; do
    [[ -f "$f" ]] && copy_agent "$f"
  done
}; then
  rollback_from_backup
  exit 1
fi

# ------------------------------------------------- user profile (name) ---

# Asked once, on first install only: the name ORION greets the user with.
# The profile lives outside skills/ and agents/ so a reinstall never overwrites it.
PROFILE_FILE="$DEST_CLAUDE/orion.json"
if [[ "$DRY_RUN" -eq 0 && ! -f "$PROFILE_FILE" && "$INTERACTIVE" -eq 1 ]]; then
  echo ""
  echo "  Profil pengguna: nama yang dipakai untuk menyapa Anda."
  printf "  Nama (kosongkan untuk 'Anda' saja): "
  read -r user_name || user_name=""
  escaped="$(printf '%s' "$user_name" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g')"
  printf '{\n  "name": "%s"\n}\n' "$escaped" > "$PROFILE_FILE"
  echo "  [OK] Tersimpan: $PROFILE_FILE"
fi

echo ""
if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "Dry run complete. No files were written."
else
  echo "Install complete."
  [[ "$NO_BACKUP" -eq 0 && -d "$BACKUP_DIR" ]] && echo "Backup saved at: $BACKUP_DIR"
  echo "Note: settings.json was NOT modified."
  echo "Verify: python \"$DEST_SKILLS/orion/scripts/orion-selfcheck.py\""
fi

if [[ -n "$WORK_DIR" && -d "$WORK_DIR" ]]; then
  rm -rf "$WORK_DIR"
fi

# Explicit success exit: exit code 2 is reserved for "update declined".
exit 0
