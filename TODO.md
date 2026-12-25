# To do

What this fork still lacks, the most important first. Take a line out when it is done.

## Try for real

Built and tested with made-up data, but not yet used as they are meant to be.

- [ ] **A match of League of Legends** with "Record every game", auto clips and the microphone on. Look at:
  - the champion, the score, and above all the result: the game may stop answering before it tells who won
  - dragons, towers and the rest on the timeline
  - Game and Voice as tracks of their own in the recording
- [ ] **Counter-Strike** with the same settings.
- [ ] **A reaction in voice chat**, and one in a real microphone. Voice chat was mostly lost until lately, and the
  microphone was only tried with sound from the desktop.
- [ ] **An upload to YouTube**: signing in, a short clip as unlisted, "Copy link" and "Open". Then one during a game.
- [ ] **Fetching the voice model** from Settings, on a computer that does not have it.
- [ ] **`python tools/smooth.py`**, with sound, and again with as many busy processes as the processor has cores. Only
  the picture was measured, without load. It needs ffplay.

## Make better

- [ ] **Fewer false "Excitement" clips.** `clip/raised.blood` was set by three examples only. Go through clips it
  saved, note which are plain talk, breathing or game sound, and set it again. Keep `tools/raised_voice.py` alike.
- [ ] **Room for recordings.** "Record every game" keeps 100 GB at first, which can be more than a disk has free.
  Think of a limit that looks at the disk.

## Before others use it

- [ ] **An installer.** The README's button gives the original Vial.
- [ ] **Updates from this fork.** `RELEASES` in `library/update.blood` is the original's, so an installed copy would
  be offered the original in place of this fork.
- [ ] **Champion pictures.** Ask Riot whether Vial may show them, and register it if need be.
- [ ] **YouTube without a key of one's own.** Google would have to check the app: that takes a home page, a privacy
  policy and a short video. Until then 100 people can sign in with one key, and it uploads 100 videos a day.
- [ ] **The old release `yamnet-v1`** can go when nobody runs a build that needs it.

## Ideas

- [ ] **Export for Discord**: make a clip small enough to send, and copy it to paste. The most useful of these.
- [ ] **Highlight reel**: the best moments of an evening in one video.
- [ ] **Upright video**, 9:16, for TikTok and Shorts.
- [ ] **Dota 2**: it tells what happens in much the same way as Counter-Strike.

Rather not, as they go against a light Vial: links and a feed of our own (servers, accounts), a webcam or an overlay
in the game, and reading the screen for games that tell nothing.

## If any of it goes to the original Vial

Not decided. One idea for each pull request, small ones first:

1. Find, star and rename
2. Microphone volume and separate tracks
3. League of Legends events
4. Marks on the timeline

Ask before offering these two, as they bend the rule that deleting asks first: "Record every game" deletes its oldest
recordings for good, and auto clips put a weaker clip in the recycle bin for a better one. YouTube and the champion
pictures are better kept here.
