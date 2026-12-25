#!/usr/bin/env bash
# Builds, signs and packs Phial: bash tools/pack.sh [--unsigned] VERSION FOLDER [DEV_JSON]
#
# What to publish ends up in FOLDER/release. With DEV_JSON, which says what build it is, it is a dev build:
# see win/identity.blood. With --unsigned, nothing is signed (so SmartScreen will warn).
#
# Needs blood, python (or py -3) and vpk, and unless --unsigned, the script that signs files:
#   git config phial.sign C:/path/to/sign-files.ps1
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

unsigned=0
if [[ "${1:-}" == --unsigned ]]; then
  unsigned=1
  shift
fi

version="${1:?which version?}"
work="${2:?into which folder?}"

if [[ "$unsigned" -eq 0 ]]; then
  sign="$(git config --get phial.sign)" || { echo "Say what signs files: git config phial.sign PATH (or pass --unsigned)" >&2; exit 1; }
  sign_file() { powershell -NoProfile -ExecutionPolicy Bypass -File "$sign" -NoCache -Path "$@"; }
fi

if python -c "" >/dev/null 2>&1; then
  py=(python)
elif py -3 -c "" >/dev/null 2>&1; then
  py=(py -3)
else
  echo "Python is not installed." >&2
  exit 1
fi

[[ ! -e "$work" ]] || { echo "$work is already there." >&2; exit 1; }
mkdir -p "$work/app" "$work/plugin" "$work/packed"
[[ -z "${3:-}" ]] || cp -- "$3" "$work/app/dev.json"

build() { blood build "$1.main" -o "$2" --release; "${py[@]}" tools/finish.py "$2" "$3" "$version"; }
build recorder "$work/app/Phial.exe" "Phial"
build library "$work/app/PhialLibrary.exe" "Phial"
build streamdeck "$work/plugin/PhialDeck.exe" "Phial for Stream Deck"

# Blood programs need Microsoft's C runtime, which a fresh Windows does not have.
runtime=("/c/Program Files (x86)/Microsoft Visual Studio/"*/*/VC/Redist/MSVC/*/x64/*CRT/vcruntime140.dll)
cp -- "${runtime[-1]}" "$work/app/"
cp -- "${runtime[-1]}" "$work/plugin/"
[[ "$unsigned" -eq 1 ]] || sign_file "$work/plugin/PhialDeck.exe"
"${py[@]}" tools/plugin.py "$work/plugin" "$version" "$work/app/Phial.streamDeckPlugin"

# vpk signs our programs, its updater and the installer as it makes them.
sign_args=()
if [[ "$unsigned" -eq 0 ]]; then
  sign_args=(--signTemplate "powershell -NoProfile -ExecutionPolicy Bypass -File \"$sign\" -NoCache -Path {{file}}")
fi
vpk pack -u Phial -v "$version" -p "$work/app" -e Phial.exe --packTitle Phial --packAuthors stefvvn \
  -i assets/phial.ico -c win -r win-x64 -o "$work/packed" --delta None --noPortable --skipVeloAppCheck \
  --shortcuts StartMenuRoot "${sign_args[@]}"

out="$work/release"
mkdir -p "$out"
cp -- "$work"/packed/*Setup.exe "$out/Phial-Setup.exe"
cp -- "$work"/packed/*-full.nupkg "$work/packed/releases.win.json" "$out/"
if [[ "$unsigned" -eq 0 ]]; then
  powershell -NoProfile -Command "if ((Get-AuthenticodeSignature -LiteralPath '$out/Phial-Setup.exe').Status -ne 'Valid') { exit 1 }" \
    || { echo "The installer is not signed." >&2; exit 1; }
fi
ls -l "$out"
