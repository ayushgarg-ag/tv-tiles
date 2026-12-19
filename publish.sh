#!/bin/bash
# Publish the tile images to the public GitHub repo "tv-tiles". Run from anywhere: bash ~/COMPUTER-SCIENCE/tv-tiles/publish.sh
set -e
cd "$(dirname "$0")"
[ -d .git ] || git init -q -b main
git add -A
git commit -qm "Update tiles" || echo "(no changes)"
if git remote get-url origin >/dev/null 2>&1; then
  git push -q origin main
else
  gh repo create tv-tiles --public --source . --push
fi
echo
echo "Done. GitHub username: $(gh api user -q .login)"
