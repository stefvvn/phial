---
name: phial-change
description: How any idea for Phial becomes something the owner can try and then ship - branch, pull request, a build they pick inside Phial, feedback, "ship it". Use at the start of every feature, fix or tweak, when there is feedback on one, and when the owner says ship it, merge it or looks good.
---

# Changing Phial

Read `AGENTS.md` first.

The owner brings ideas and tries results. Everything between is yours, without being asked: a branch, a pull
request, and a build of it that they pick by name in the Phial on **their own computer**. This computer is only
for agents. Never hand over a path, an `.exe`, an installer or a link to one, or a command to run: they have
Phial, and everything reaches them inside it. Something to try is a name under **Builds**; something released is a
version number, which their Phial offers as an update. If neither works for a change, fix that; do not make
another way in.

## Starting

One idea, one branch, one pull request. Branch from an up-to-date `origin/main`; in a worktree when the main
checkout has other work in it. Nothing is committed to `main` itself. An idea that needs another one that is
not shipped yet branches from that one, and its pull request says so with its base.

## Making it

1. Fix the cause. For anything slow or uneven, measure before and after.
2. `blood check --all-errors`, and the tests of the packages you touched. Test new logic in `clip`, `win` or
   `library` where it can be tested without a window.
3. Build it and use it, here. Take a screenshot of every page that changed and look at it.
4. After any change to recording, saving or sound: `python tools/smooth.py`, and `python tools/smooth.py 16`
   (the number of cores). Compare with the numbers it names as good.
5. Keep each file's line endings, and update `README.md` and `AGENTS.md` where they are no longer true.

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

"Ship it", "looks good" or "merge it" means: bring the branch up to date with `origin/main`, check and test
again, and squash-merge the pull request with its branch deleted. Then, on an up-to-date `main`,
`bash tools/dev.sh`: that takes the merged build off the list and makes `main` the build of everything shipped.
Point pull requests that were based on this one at `main`, and remove the worktree.

**Shipping is not releasing**: nobody else gets the change until a release, so do not start one, and say that it
goes out with the next.
