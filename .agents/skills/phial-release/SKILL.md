---
name: phial-release
description: Release Phial to everyone who has it installed. Use when the owner says "ship it", asks for a release, to put it out, or to publish an update.
---

# Releasing Phial

**Phial builds are always unsigned**, including stable releases and dev builds. Use `tools/pack.sh --unsigned`.
No signing configuration is needed. The stock `tools/release.sh` and `tools/dev.sh` invoke signed packaging,
so follow their steps with the unsigned pack command and the Phial remote.

There is one track: every installed copy offers the newest GitHub release as an update. A release goes out when the
owner says "ship it", which is merging and releasing, or asks for one. What was only merged waits on `main` until then. Builds for the owner to try are not releases: see [phial-change](../phial-change/SKILL.md).

1. Be in the main checkout, on `main`, up to date with `main` on the Phial remote, with nothing uncommitted. If there are
   changes that are not yours, ask whose they are; do not commit or stash them.
2. See what goes out: `git log --oneline $(git describe --tags --abbrev=0 --match 'v*')..HEAD`. If recording, saving or
   sound changed, run `python tools/smooth.py` on a fresh build. It needs the computer to itself. If the owner is
   using it and wants the release now, publish it and tell them that this was not run.
3. Pick the next `0.1.N` from the Phial tags. Run `blood check --all-errors` and then `blood test` for
   `clip`, `win`, `recorder`, `library` and `streamdeck` in sequence.
   - Pack with `bash tools/pack.sh --unsigned VERSION dist/VERSION`, replacing VERSION with the number.
   - Tag the tested commit `vVERSION` and push the tag to the Phial remote. Create a draft release, include
     "This update is unsigned." in the notes and upload the three files from `dist/VERSION/release`.
   - Check the assets before publishing as latest. Verify the public package size and SHA-256 against
     `releases.win.json`. If interrupted, inspect existing tags, drafts and packages before resuming.
4. Try the update as users get it: install the version before from `dist/OLD/release/Phial-Setup.exe --silent`,
   run `%LOCALAPPDATA%\Phial\current\PhialLibrary.exe --update`, and see that `current\sq.version` names the new
   one. GitHub takes up to half a minute to call it the latest. Skip this if Phial is installed for real on
   this computer.
5. Clean up: `%LOCALAPPDATA%\Phial\Update.exe --silent uninstall`, and the settings the test made.
6. Tell the owner the version number, so that they can see they have it (Settings, About), and what is new in it,
   in their words. No installer and no link to one: their Phial offers the update.

Every release has the same three files: `Phial-Setup.exe`, for people who get Phial for the first time,
`Phial-0.1.N-full.nupkg` and `releases.win.json`, for those who have it. The site links to the installer by that
name, so it is never called anything else, and there is never one of a dev build.
