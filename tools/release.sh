#!/usr/bin/env bash
# Builds, signs and publishes a release of Phial. There is one track: every installed copy offers
# the newest release here as an update. Builds to try are published by tools/dev.sh.
#
#   bash tools/release.sh                    the next version, published on GitHub
#   bash tools/release.sh --pack VERSION     only packs into dist/VERSION, for trying out
#
# Needs gh, and what tools/pack.sh needs.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

if [[ "${1:-}" == --pack ]]; then
  version="${2:?which version?}"
  exec bash tools/pack.sh "$version" "dist/$version"
fi

[[ -z "$(git status --porcelain)" ]] || { echo "Commit everything first." >&2; exit 1; }
[[ "$(git branch --show-current)" == main ]] || { echo "Releases come from main." >&2; exit 1; }
git fetch --quiet --tags --force origin
git merge-base --is-ancestor origin/main HEAD || { echo "origin/main has commits that are not here. Pull first." >&2; exit 1; }
last="$(git tag --list 'v0.1.*' --sort=-v:refname | head -n 1)"
version="0.1.$(( ${last##*.} + 1 ))"
for p in clip win recorder library streamdeck; do blood test "$p"; done
bash tools/pack.sh "$version" "dist/$version"

git tag "v$version"
git push --quiet origin main "v$version"
# The installed copies read "latest", so the release appears only once every file is there.
gh release create "v$version" "dist/$version/release"/* --draft --verify-tag --title "Phial $version" --generate-notes --notes-start-tag "$last"
gh release edit "v$version" --draft=false --latest
