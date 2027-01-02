# Overwatch: moments from the finished recording

2 January 2027 · A build has it, off at first. What is left is trying it with the owner's own recordings, and the limits below.

## What is there

Once a recording is finished and no game runs, Phial looks through the file, eight pictures a second, and marks eliminations, assists, deaths, victory and defeat. They show on the timeline and make the recording's Moments and highlights. The switch is in Overwatch's row under Settings > Games.

[Looking through recordings](../looking-through.md) says how that works for any game. What is only about Overwatch is in `clip/overwatch.blood`: it reads the notices under the crosshair and the word at the end of a match.

Nothing is read while the game runs. An earlier version read the picture live, in the recorder; it was taken out before it was ever in a build.

[tools/overwatch.py](../../tools/overwatch.py) does the same with a recording. Keep the numbers in both alike. It needs FFmpeg on PATH and Python with NumPy and opencv-python-headless, and writes only seconds and kinds of events:

```sh
python tools/overwatch.py match.mp4 --labels labels.csv > events.csv
python tools/test_overwatch.py
```

The labels are optional: a CSV with the header `seconds,event`, with `kill`, `assist`, `death`, `victory` or `defeat` and when each was first seen. Each label is matched once, within a second.

## How a notice is told

- It is a strip in the middle with a sign, a name and, when the player has that on, the share of the damage. The signs are compared as shapes, drawn by hand in the source, in any colour. On a light colour the game writes dark, so a sign may be the other way round.
- The strip is centred, so its words must end as far from the middle as its sign begins. That sorts out nearly all else that looks alike.
- "Eliminated somebody's mech" is longer than any name and no elimination.
- Four looks must agree, half a second, and it counts once. A new notice pushes the others down, so one that stays in its place is the same one.
- Others' notices do not count: a kill cam has nearly black bars above and below, the Play of the Game follows the result, and only the player's own eliminations have the share of the damage.
- The result is compared with the word, drawn from strokes, in the brightest channel, as it takes the colour of the team.

## How well it does

Six published videos of late 2026 were studied, with different heroes, colours and settings. Four of them were labelled by eye, and Phial's own program read them:

| | Eliminations | Assists | Deaths | False |
| --- | --- | --- | --- | --- |
| Two matches used for making it | 22 of 22 | 9 of 9 | 7 of 7 | 0 |
| Half an hour of several matches, three of them not used for making it | 61 of 62 | not labelled | 11 of 11 | 0 |
| A video that its maker had cut | 51 of 52 | not labelled | 9 of 11 | 0 |

- The elimination missed in the second row was readable in one look only. In the third row the video jumps within half a second of the notice, each time; a recording of Phial's has no such cuts.
- All six victories in them were found. Two marks that were not on the list, an elimination and an assist, turned out to be right when looked at.
- **Four looks must agree, not three.** Each video was read from four starts a little apart. With three looks, two of the four videos had a false elimination at some of the starts; with four there was none at any. The third row is what that costs.
- It is few players' matches, and the number of looks was settled on these same videos. The owner's own recordings are the next test.

An hour of 1080p at 60 pictures a second takes some seven minutes at idle priority, with about 180 MB in the program that does it, which then ends. Most of that is decoding.

## What it cannot do

- **The result in other languages.** The notices are shapes and work in any; the word is English.
- **Defeat** was in none of the videos. Its word is drawn like the other one and has only been tried with drawn pictures.
- **Recordings do not follow matches.** An automatic recording goes from the start of the game to its end. A missed start of a match would lose footage.
- **Auto clips** are made while playing, so there are none of Overwatch's eliminations. A recording's highlights have them.
- **With the share of the damage off**, a teammate's elimination cannot be told from the player's while they are dead and watch, so none count from 3.5 to 11 seconds after a death.
- **Other shapes than 16:9** use the middle of the picture, and have not been tried with the game. HDR and other sizes of the display's parts neither.
- A new season can change how it looks. Then the signs in both files are to be drawn again.

## Why the picture

Every game Phial understands tells of itself: over a local address, or in a log. For Overwatch we found no such thing.

- There is no official feed of a running match, and no official way to ask for a finished one. Players have [asked Blizzard for it](https://us.forums.blizzard.com/en/blizzard/t/subject-developer-inquiry-overwatch-match-data-api-access/59808).
- Overwolf offers [events for Overwatch](https://dev.overwolf.com/ow-native/live-game-data-gep/supported-games/overwatch-2), such as the start of a match, deaths and assists. They come with Overwolf's own program running, which Phial does not want to need.
- Reading the game's memory or putting code into it is out of the question. It is what cheats do and what anti-cheat looks for, and an account could be lost for it.

What is left is what Phial has anyway: the recording.

## What Blizzard may think of it

In 2018 Blizzard banned Visor and similar programs ([Variety](https://variety.com/2018/gaming/columns/blizzards-ban-on-third-party-overwatch-apps-was-never-about-competitive-integrity-1202961745/)), which watched the picture and told players during the match what they would not have noticed. So these are the rules for Phial, whatever else changes:

- Nothing is read while the game runs: only the user's own finished video, from the disk.
- Only what already happened to the player is kept: never where enemies are, their ultimates or their health.
- Nothing that was seen leaves the computer.
- It is off until the user turns it on, and Settings says what it does.

The [license agreement](https://www.blizzard.com/en-us/legal/fba4d00f-c7e4-4883-b8b9-1b4500a402ea/blizzard-end-user-license-agreement), revised 21 March 2024, forbids in 1.C under "Data Mining" to "use any unauthorized process or software that intercepts, collects, reads, or 'mines' information generated or stored by the Platform". We take that to be about programs that run along with the game. A look through a video file afterwards touches neither the game nor its service. The text does not say so itself, and this is no promise that Blizzard agrees.
