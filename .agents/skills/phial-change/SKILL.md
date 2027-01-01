---
name: phial-change
description: How any idea for Phial becomes something the owner can try and then ship - branch, pull request, a build they pick inside Phial, feedback, "ship it". Use at the start of every feature, fix or tweak, when there is feedback on one, and when the owner says ship it, merge it or looks good.
---

# Changing Phial

Read `AGENTS.md` first.

The owner brings ideas and tries results. Everything between is yours, without being asked: a branch, a pull
request, and a build of it that they pick by name in **their own Phial**. It runs on this computer too, which is
also where they play. Never hand over a path, an `.exe`, an installer or a link to one, or a command to run: they have
Phial, and everything reaches them inside it. Something to try is a name under **Builds**; something released is a
version number, which their Phial offers as an update. If neither works for a change, fix that; do not make
another way in.

## Starting

One idea, one branch, one pull request. Branch from an up-to-date `origin/main`; in a worktree when the main
checkout has other work in it. Nothing is committed to `main` itself. An idea that needs another one that is
not shipped yet branches from that one, and its pull request says so with its base.

## Making it

1. Fix the cause. For anything slow or uneven, measure before and after.
2. Test it, as below.
3. Keep each file's line endings, and update `docs/features.md` and `AGENTS.md` where they are no longer true. `README.md`
   is a short showcase: only what most people would want to see goes there. Its pictures are of made-up games, never of
   anyone's own clips.

## Testing

In this order. The first two need nothing from the owner, so they always happen before a build is handed over. The
third needs the computer to itself.

1. **Tests without a window.** `blood check --all-errors`, then `blood test` for `clip`, `win`, `recorder`, `library`
   and `streamdeck`, one after the other: two at once in one checkout get in each other's way. New logic gets a
   test. Where something is drawn and what a press or a key does can be tested too, in `library/drawn.blood`. Break
   the code once to see that a new test notices.
2. **The build.** It is packed and published, and what GitHub serves has the checksum in `dev.json`. While the owner
   uses the computer, run builds and tests at low priority (`nice -n 19`).
3. **On the screen**, only when the owner says that the computer is free:
   - Build it, use it, and look at a screenshot of every page that changed, also in the classic look, in a narrow
     window and in full screen where that matters. Tests do not see what looks wrong.
   - After any change to recording, saving or sound: `python tools/smooth.py`, and `python tools/smooth.py 16` (the
     number of cores). Compare with the numbers it names as good.
   - One recorder runs at a time, so their Phial is quit for this. Start it again afterwards, and put back the
     settings and clips folder of the dev build ("Trying it out" in `AGENTS.md`).
4. **The owner** tries the build under Builds and says what is wrong.

If the computer is not free, do not wait with the build: hand it over, and say plainly what was not tried on the
screen. Do that part once they say it is free. What it finds is a change like any other.

## Handing it over

1. Commit, push, and open the pull request. **Its title is the name in the list of builds**: what is different,
   in a few plain words, about 40 letters at most. "Dark glass and blood", not "Refactor skin.blood".
2. `bash tools/dev.sh`. It tests, builds, signs and publishes this branch as a build to try, in about two
   minutes. It takes the place of the branch's build before, and nobody else is offered it.
3. Tell the owner, in a few lines: "Pick **<the title>** under Builds", what to try, and anything that is not
   finished. Not what you did.

Feedback goes on the same branch and pull request: change it, push, `bash tools/dev.sh` again. Phial then shows
"New build" to them.

Dev builds have settings and clips of their own (`win/identity.blood`), but they share those with each other.
So a build must cope with what another one saved: new fields with defaults, no new meaning for old ones. If a
build cannot start or cannot get to the list, the owner is stuck on it until they run `Phial-Setup.exe` from the
site again: start it once here before publishing changes to starting up, updating or the page of builds.

## Shipping

"Ship it" means merge it **and release it**. "Looks good" or "merge it" is only the merging.

To merge: bring the branch up to date with `origin/main`, check and test
again, and squash-merge the pull request with its branch deleted. Then, on an up-to-date `main`,
`bash tools/dev.sh`: that takes the merged build off the list and makes `main` the build of everything shipped.
Point pull requests that were based on this one at `main`, and remove the worktree.

After "ship it", go on with [phial-release](../phial-release/SKILL.md) without asking again. If something was not
tried on the screen yet, say so with the version number; it does not hold up what they asked for. After only
merging, say that it goes out with the next release.
