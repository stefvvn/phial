# Looking through recordings

Most games Phial knows say what happens in them: over a local address, or in a log. Some say nothing. For those Phial can look through a recording once it is finished, read a few small pieces of its picture, and put what it found on the timeline. Overwatch is the first, and so far the only one: [what it finds, how well, and what it cannot do](roadmap/overwatch.md).

It is off until a game is switched on in its row under Settings > Games.

## What must stay true

- **Nothing is read while a game runs**, neither the game nor its picture. Only finished files are, from the disk.
- Only what already happened to the player is kept, and nothing that was seen leaves the computer.
- The video is never changed.
- It takes nothing from a game or a recording: it runs at idle priority, and ends when a game starts.
- The recorder keeps none of its memory, and a crash of a decoder cannot reach it. So it is a program of its own, which ends after one video.

## From a recording to its marks

| Step | Where |
| --- | --- |
| Which games there are: key, name, program, how often to look, version of the reader | `clip/sights.blood`, `SIGHTS` |
| The recorder picks the newest video that nobody looked through, once no game runs and nothing is being recorded or saved | `recorder/look.blood`, `next_unseen` in `clip/seen.blood` |
| It starts `PhialLibrary.exe look <game> <file>`, which opens no window | `look_into` in `library/looked.blood` |
| The graphics card decodes the file, or the processor when that cannot, and gives a picture every so often | `win/scan.blood` |
| The pieces the reader wants are cut out, as if every picture was 1280 × 720 | `Cutter` in `clip/pieces.blood` |
| The reader gets them one picture after the other and says what happened | `Eyes` in `clip/sights.blood`, such as `clip/overwatch.blood` |
| What was found goes into `%LOCALAPPDATA%\Phial\seen`, a small file for each video | `clip/seen.blood` |
| The window adds it to the video's own marks | `add_seen` in `library/looked.blood` |

The file is named after the video's time and size, which stay when it is renamed or moved, and after the version of the reader. Videos of the last seven days are looked through, also clips and copies of them. One that cannot be read is tried again after the next start.

The page of a video that may be looked through keeps the room for marks and their keys from the start (`has_signs`), so it does not move when they come.

## Another game

Look at its rules about other programs first, each game on its own: [what we found for Overwatch](roadmap/overwatch.md#what-blizzard-may-think-of-it). Then:

1. **Label some matches by hand.** Write down when each thing was first seen, in several videos with other settings, and keep some of them aside. Everything is measured against that. Keep recordings, labels, pictures and players' names out of this repository.
2. **Write the reader**, a struct that is `Eyes` in a file of its own in `clip`:
   - `pieces`: which parts of a picture of 1280 × 720 it reads. Small ones: each costs time in every picture.
   - `wants`: whether it needs piece `i` of the next picture. What is not wanted is empty and costs nothing.
   - `see`: gets the pieces in BGRA and gives `Mark`s, each from when it was first seen.

   `Pattern` in `clip/pieces.blood` says how alike a place and a small drawn picture are, in any brightness.
3. **Add its row to `SIGHTS`**, with the folder its clips are in and its program.
4. **Say which reader is for its key** in `look_into`.
5. **Add its row to `clip/known.blood`** under the same key, with every kind of mark it can find. Its switch, its name for clips and the rest follow from the key.

Nothing in the recorder, in `win` or in the pages has to know of it. The tests in `clip/sights.blood` check what must agree; add the reader to `keeps_to_it` there, and give it tests with pictures drawn from nothing, like those of Overwatch.

## What we learned about reading pictures

- **Ask more than once.** A single look mistakes scenery for a notice now and then. Count a thing when several looks in a row have it, and measure that with the first look at other moments: what is right by chance at one start is wrong at another.
- **Shapes last longer than colours.** Players change colours, and teams have their own. Compare the shape, and let it be lighter or darker than what is behind it.
- **Use how it is laid out.** That a notice is centred sorts out nearly all else that looks alike.
- **Know whose it is.** After a death the camera follows somebody else, and at the end there are replays.
- **Raise the version** in `SIGHTS` when the reader gets better. Recent videos are then looked through again, and older ones keep what was found.
