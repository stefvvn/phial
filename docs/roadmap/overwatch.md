# Overwatch: moments from the picture

Idea · 30 December 2026 · nothing of it is built. It waits for recordings to try it on (see [What is needed first](#what-is-needed-first)).

**Player outcome** — An Overwatch recording has the same marks as one of League of Legends or Counter-Strike: eliminations, deaths, the play of the game, and how the match ended. Auto clips save a multikill, and a recording follows each match.

## Why the picture

Every game Phial understands tells of itself: over a local address, or in a log. For Overwatch we found no such thing.

- There is no official feed of a running match, and no official way to ask for a finished one. Players have [asked Blizzard for it](https://us.forums.blizzard.com/en/blizzard/t/subject-developer-inquiry-overwatch-match-data-api-access/59808).
- Overwolf offers [events for Overwatch](https://dev.overwolf.com/ow-native/live-game-data-gep/supported-games/overwatch-2), such as the start of a match, deaths and assists. They come with Overwolf's own program running, which Phial does not want to need.
- Reading the game's memory or putting code into it is out of the question. It is what cheats do and what anti-cheat looks for, and an account could be lost for it.

What is left is what Phial has anyway: the picture it records.

## What Blizzard may think of it

In 2018 Blizzard banned Visor and similar programs ([Variety](https://variety.com/2018/gaming/columns/blizzards-ban-on-third-party-overwatch-apps-was-never-about-competitive-integrity-1202961745/)), which watched the picture and told players during the match what they would not have noticed. So these are the rules for Phial, whatever else changes:

- Nothing is shown, said or sounded during a match because of what was seen in it.
- Only what already happened to the player is kept: never where enemies are, their ultimates or their health.
- Nothing that was seen leaves the computer.
- It is off until the user turns it on, and Settings says in one line what it does.

That makes it a bookmark in a recording. It is no promise that Blizzard agrees, so look at their rules again before it is released.

## What to look for

| What | Where on the screen | How it can be told | Mark |
| --- | --- | --- | --- |
| An elimination | the message under the crosshair | its shape and colour appear, one line for each | Kill |
| An assist | the same place, other words | the words differ, the shape hardly | Assist, or leave it out |
| Own death | the whole picture | the death view and its respawn timer | Death |
| Play of the game | the whole picture, after the match | its title card | Own kind, or a note |
| Victory or defeat | the middle, large | the banner's shape and colour | Victory, Defeat |
| A match begins and ends | the hero choice, then the banner | the two together | what a recording follows |

The kill feed at the top right also has it all, but in small names. Reading names needs text recognition and knowing which name is the user's, so it is the second choice.

## How it could work

1. **A small crop, a few times a second.** The graphics card already has each picture. It copies one or two small areas (say 400 × 120 at 1080p) at 4 to 5 a second, scaled down and grey or in few colours. The whole picture is never read back.
2. **Cheap first, careful after.** A first look asks only whether anything changed there. Only then is it compared with the known shapes.
3. **Shapes rather than words.** Compare outlines with a few templates, or use a small network such as the one for laughter (`clip/voice.blood`), under 1 MB. Shapes work in every language; words do not.
4. **More than one picture has to agree.** An elimination stays on the screen for about two seconds, so ask for it in two looks in a row. That takes away most false ones and still counts two that follow closely, as each has a line of its own.
5. **The rest is there.** Marks, auto clips, highlights, headings and what a recording follows take what `clip/marks.blood` calls a `Mark` and a `MatchPhase`, as for the other games.

The pure part (a crop in, marks out) belongs in `clip/overwatch.blood` with tests. A task of its own in the recorder looks at the crops.

**The video task never waits for it.** It hands a crop over when there is room and drops it otherwise. A clip or a recording must be the same with it on and off.

## What can go wrong

- **Size and shape**: 1080p, 1440p, 4K, ultrawide, and a game that renders at one size and shows another. Areas have to be fractions of the height, measured from the middle.
- **The player's settings**: colours for colour-blind players, the size of the display's parts, a crosshair that covers some of it, and turned-off messages.
- **Languages**: the words change and so does their width.
- **Heroes and seasons**: some abilities cover the middle, and a new season may change how it all looks. Templates should be a file that can be renewed on its own, checked like `voice.bin`.
- **HDR**: the colours are others. Compare light and dark first.
- **Watching others**: after a death the camera follows a teammate, and their eliminations must not count. The same goes for replays, the play of the game and spectating.

## What is needed first

**Three to five recorded matches**, with the game's sound, at the settings that are usually played with. Good to have among them:

- a win and a loss, each recorded until after the play of the game;
- one with several eliminations in a few seconds, and one with a long time dead and watching a teammate;
- different heroes, also one whose abilities cover the middle of the picture;
- if possible one at another resolution or in another language.

They stay on the computer they were made on. They, and pictures from them, are not put into this repository.

## Steps

1. **By hand**: go through the recordings and write down the time of each elimination, death and result. That is what everything is measured against.
2. **A script on the files** (`tools/overwatch.py`), no part of Phial: cut out the areas, try templates, compare with the list. Nothing in the app is touched for this.
3. **Decide.** Go on only when it finds **at least 95 %** of eliminations and deaths with **at most 1 false one in a match**, on matches that were not used to make the templates. If it does not, stop here or keep only victory, defeat and deaths, if those are good enough.
4. **Cost**: the same in the recorder, with the game running. At most 0.5 % of the processor, and `python tools/smooth.py` as good as without it.
5. **A build to try**, off at first, with its row in "What Phial knows of your games" saying what it cannot see.

## Afterwards

If it works, the same code with other areas and shapes could serve games that also tell nothing, such as Marvel Rivals or Call of Duty. Each has its own rules about programs like this, so each is looked at on its own.
