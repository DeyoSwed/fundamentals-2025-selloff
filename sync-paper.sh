#!/usr/bin/env bash
# Sync paper_2023/ with the Overleaf-linked repo DeyoSwed/Economic-fundamentals-In-a-period-of-rapid-expansion.
#
#   ./sync-paper.sh pull   # bring in edits made in Overleaf
#                          #   (first: Overleaf > Menu > GitHub > Push changes)
#   ./sync-paper.sh push   # send edits made here to Overleaf
#                          #   (then:  Overleaf > Menu > GitHub > Pull changes)
#
# Never force-push to the paper repo: rewriting its history breaks Overleaf's sync.
set -euo pipefail

REMOTE=paper
URL=git@github.com:DeyoSwed/Economic-fundamentals-In-a-period-of-rapid-expansion.git
BRANCH=main
PREFIX=paper_2023

cd "$(git rev-parse --show-toplevel)"

if ! git remote get-url "$REMOTE" >/dev/null 2>&1; then
  git remote add "$REMOTE" "$URL"
fi

if [ -n "$(git status --porcelain)" ]; then
  echo "Commit or stash your changes first; subtree needs a clean working tree." >&2
  exit 1
fi

case "${1:-}" in
  pull)
    git subtree pull --prefix="$PREFIX" "$REMOTE" "$BRANCH" \
      -m "Sync paper from Overleaf"
    ;;
  push)
    git subtree push --prefix="$PREFIX" "$REMOTE" "$BRANCH"
    echo "Pushed. Now open Overleaf > Menu > GitHub > Pull changes."
    ;;
  *)
    echo "Usage: $0 pull|push" >&2
    exit 1
    ;;
esac
