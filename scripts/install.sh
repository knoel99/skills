#!/usr/bin/env bash
# Link each skill into SKILLS_DIR, keeping the original Claude default.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${SKILLS_DIR:-${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}}"
mkdir -p "$DEST"

for link in "$DEST"/*; do
  [[ -L $link && ! -f $link/SKILL.md ]] || continue
  name=${link##*/}
  case "$(readlink "$link")" in
    "$REPO_ROOT/skills/$name"|"$REPO_ROOT/skills/grokbot/$name"|"$REPO_ROOT/skills/general/$name")
      rm "$link" ;;
  esac
done

count=0
for skill in "$REPO_ROOT"/skills/*/SKILL.md; do
  [[ -f $skill ]] || continue
  dir=${skill%/*}
  name=${dir##*/}
  dest="$DEST/$name"
  if [[ ! -e $dest && ! -L $dest ]]; then
    ln -s "$dir" "$dest"
  elif [[ ! $dest -ef $dir ]]; then
    echo "  ! skipped $name: $dest already exists"
    continue
  fi
  count=$((count+1))
done

echo "✓ $count skills linked into $DEST"
