# Overwatch: moments from the finished recording

2 January 2027 · A build has it, off at first. What is left is trying it with the owner's own recordings, and the limits below.

## What is there

Once a recording is finished and no game runs, Phial looks through the file, eight pictures a second. `clip/overwatch.blood` reads the notices under the crosshair and the word at the end of a match, and gives marks for eliminations, assists, deaths, victory and defeat. They show on the timeline and make the recording's Moments and highlights. The switch is in Overwatch's row under Settings > Games.

- `recorder/look.blood` starts `PhialLibrary.exe look <file>` for one video at a time, at idle priority, and ends it when a game starts. It begins that video again later.
- `win/scan.blood` decodes the file with the graphics card, or with the processor when that cannot.
- The video is never changed. What was found is in a small file of its own, by the video's time and size (`clip/seen.blood`), and the window adds it to the list (`library/looked.blood`).
- Clips of Overwatch and copies made of them are looked through too, those of the last seven days.

Nothing is read while the game runs. An earlier version read the picture live, in the recorder; it was taken out before it was ever in a build.

[tools/overwatch.py](../../tools/overwatch.py) does the same with a recording. Keep the numbers in both alike. It needs FFmpeg on PATH and Python with NumPy and opencv-python-headless, and writes only seconds and kinds of events:

```sh
python tools/overwatch.py match.mp4 --labels labels.csv > events.csv
python tools/test_overwatch.py
```

The labels are optional: a CSV with the header `seconds,event`, with `kill`, `assist`, `death`, `victory` or `defeat` and when each was first seen. Each label is matched once, within a second. Keep recordings, labels and pictures out of this repository.

## How a notice is told

- It is a strip in the middle with a sign, a name and, when the player has that on, the share of the damage. The signs are compared as shapes, drawn by hand in the source, in any colour. On a light colour the game writes dark, so a sign may be the other way round.
- The strip is centred, so its words must end as far from the middle as its sign begins. That sorts out nearly all else that looks alike.
- "Eliminated somebody's mech" is longer than any name and no elimination.
- Three looks must agree, and it counts once. A new notice pushes the others down, so one that stays in its place is the same one.
- Others' notices do not count: a kill cam has nearly black bars above and below, the Play of the Game follows the result, and only the player's own eliminations have the share of the damage.
- The result is compared with the word, drawn from strokes, in the brightest channel, as it takes the colour of the team.

## How well it does

Six published videos of late 2026 were studied, with different heroes, colours and settings. Measured against notices labelled by eye:

| | Eliminations | Deaths | False |
| --- | --- | --- | --- |
| Three matches used for making it | 74 of 74 | 17 of 18 | 0 |
| A match it had not seen, first version | 10 of 16 | 4 of 4 | 1 |
| Three more it had not seen, second version | 45 of 46 | 7 of 7 | 1 |
| The same three, as it is now | 45 of 46 | 7 of 7 | 0 |

The third row is the fair one: 98 % with one false one in three matches, which is within the gate under Steps. Those matches are one player's, from one video. The elimination it misses was readable in one look only. The result was missed in one of the three then, and is found in all now.

PORT

## What it cannot do

- **The result in other languages.** The notices are shapes and work in any; the word is English.
- **Defeat** was in none of the videos. Its word is drawn like the other one and has only been tried with drawn pictures.
- **Recordings do not follow matches.** An automatic recording goes from the start of the game to its end. A missed start of a match would lose footage.
- **Auto clips** are made while playing, so there are none of Overwatch's eliminations. A recording's highlights have them.
- **With the share of the damage off**, a teammate's elimination cannot be told from the player's while they are dead and watch, so none count from 3.5 to 11 seconds after a death.
- **Other shapes than 16:9** use the middle of the picture, and have not been tried with the game. HDR and other sizes of the display's parts neither.
- A new season can change how it looks. Then the signs in both files are to be drawn again.

**Player outcome** — An Overwatch recording has the same marks as one of League of Legends or Counter-Strike: eliminations, assists, deaths, and how the match ended. Several eliminations in a row are one of its highlights.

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

## What can go wrong

- **Size and shape**: 1080p, 1440p, 4K, ultrawide, and a game that renders at one size and shows another. Areas have to be fractions of the height, measured from the middle.
- **The player's settings**: colours for colour-blind players, the size of the display's parts, a crosshair that covers some of it, and turned-off messages.
- **Languages**: the words change and so does their width.
- **Heroes and seasons**: some abilities cover the middle, and a new season may change how it all looks. Templates should be a file that can be renewed on its own, checked like `voice.bin`.
- **HDR**: the colours are others. Compare light and dark first.
- **Watching others**: after a death the camera follows a teammate, and their eliminations must not count. The same goes for replays, the play of the game and spectating.

## Steps

1. **By hand**: go through the recordings and write down the time of each elimination, death and result. That is what everything is measured against.
2. **A script on the files** (`tools/overwatch.py`), no part of Phial: cut out the areas, try templates, compare with the list.
3. **Decide.** Go on only when it finds **at least 95 %** of eliminations and deaths with **at most 1 false one in a match**, on matches that were not used to make the templates. If it does not, stop here or keep only victory, defeat and deaths, if those are good enough.
4. **Cost**: nothing while the game runs.
5. **A build to try**, off at first, with its row in "What Phial knows of your games" saying what it cannot see.

## Afterwards

If it works, the same code with other areas and shapes could serve games that also tell nothing, such as Marvel Rivals or Call of Duty. Each has its own rules about programs like this, so each is looked at on its own.
