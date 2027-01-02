# Working on Phial

A clip recorder for Windows in [Blood](https://blood-lang.org) (forked from Vial). It exists to be light and to just work:
no Electron, no bloat, no modes, next to no processor, memory or disk while it runs.

The owner comes with ideas and tries what comes of them in their own Phial. That one runs on this computer too, and
they play games here. So every idea becomes a branch, a pull request, and a build of it that the owner picks inside
Phial. Do all of that without being asked, and never tell them to run a file from here. "Ship it" means merge it and
release it.

- Making a change, and how it is tested: [.agents/skills/phial-change](.agents/skills/phial-change/SKILL.md)
- Releasing: [.agents/skills/phial-release](.agents/skills/phial-release/SKILL.md). When the owner says "ship it" or
  asks for a release.
- Design language: [DESIGN.md](DESIGN.md). Follow it for every UI surface, mockup, icon, and theme token.

This repository is public. Keep names, machine paths and keys out of it.

## What must stay true

- Recording never stutters: not while a clip is saved, not in a game that uses the whole computer. The
  video task never waits for a lock (`try_with`, and what did not fit waits its turn). Check with
  `python tools/smooth.py` and again with as many busy processes as the processor has cores.
- What is recorded is as large as the settings say (`win/encoder.blood`). The encoder's ceiling is the bit rate itself: it
  makes up for what a still desktop did not use, and with a higher ceiling a whole game was half as large again. Measure
  that after minutes of a still picture, never with a new encoder, which keeps to the rate either way.
- There is one keyframe a second, and `Encoder.submit` asks for it by the clock. The encoder's own count (`GOPSize`) is twice
  as long, so it never comes first: with the same length there were two keyframes in a row every second, which cost
  6 % of the bit rate and a block of the ring for a single picture.
- The ring takes about as much memory as it holds (`Track.room` in `clip/ring.blood`). A buffer that grows by itself
  doubles, so blocks are made and grown by their own rule, and what one did not use is given back when the next starts.
- An encoder is closed only when it has given its last picture and its threads had time to end (`Encoder.close`). NVIDIA's
  crash the program otherwise. That takes 0.2 s, so it is closed only when the ring starts again or a film is done.
- A press is answered with a sound at once, before anything is saved.
- Phial's own sounds are not in clips (`Echo` in `win/audio.blood`). They are nearly notes, so under a note or music they
  fit about as well a little off their place: what the game played until then is taken out of both first (`habits`).
- Clips are as loud as the game was, whatever Windows' volume is: most outputs are recorded after it, so
  `Listener` makes up for it. Try at 30 % volume too.
- Sound and picture start together in the file, without its edit list: Windows' player ignores that
  (`Movie.align`). Sound levels copies (`clip/levels.blood`, `export_levels` in `library/files.blood`) keep the pictures,
  make the three sound tracks anew from the game and microphone with a soft look-ahead limiter, leave quiet sound at
  100 %/100 % unchanged, work in pieces, and never change the original.
  Blocks of sound follow each other unless there is a real gap (`goes_on_at`): an MKV rounds their times, and moving
  sound to those crackles, and in what is encoded (`win.transcode`) it makes a film Phial cannot cut. Check with noise,
  not with a tone.
- Clips are asked for with hotkeys first, and with the Stream Deck plugin, which sends no keys.
- Settings from older versions keep working: new fields have defaults.
- Pages do not move as things load. Have what a page shows ready before it is drawn.
- The first-start page ("Welcome to Phial", `welcome` in `library/view.blood`) is seen only with a new install:
  no settings file and nothing left of earlier use, or a file written before the page was left (`welcomed`,
  `welcome_shown` and `loaded_settings` in `clip/settings.blood`). There is only a file once something was changed, so
  clips, stars, tags, session changes and trims also tell of earlier use (`used_before` in `win/identity.blood`). An existing file
  without the field, a damaged or an unreadable one never shows it, and loading marks it welcomed so saving never
  brings the page back. Start clipping or Escape leaves the page and saves it;
  Settings > About opens it again. Its folders of other programs are looked for once in the worker
  (`DefaultFolders`) and shown last, at most three, added to `other_folders` in place and never copied or changed.
- Watching highlights (`clip/highlights.blood`, `library/state.blood`) only plays ranges in the existing player: it
  makes no files and changes no trim. On a recording's page **Moments** (`library/controls.blood`,
  `library/highlight_view.blood`) opens its moments in order with time, reason, length and a check mark: a row puts it
  in or takes it out, its time goes there in the player, and Save highlights, Watch and Phial's choice act on that
  choice; with none chosen Save and Watch are off. It counts only while that recording is open, is written to no file
  and is forgotten when another clip opens; the list's **Save highlights** menu keeps Phial's choice. Candidates are
  already merged and apart, so any subset saves without overlap (two that touch become one stretch), and Phial's unchanged choice is exactly
  `clip.highlights`. If the open recording grows or its marks arrive later, its moments are worked out again: a moment
  still there under the same start keeps what the user changed, new ones start as Phial chose them, and one that is
  gone goes with its change.
- Deleting asks first and goes to the recycle bin. The one exception is `recorder/tidy.blood`, which keeps the
  recordings Phial makes on its own within the room the user set. It runs when `auto_record` or any game's profile
  wants automatic recording, and it may only delete those automatic ones (`sess` in the file), with the name they were
  saved under and no star or tag, and nothing when the stars or tags cannot be read. A profile never makes anything
  else deletable.
- A recording the user did not start shows the game only: what is on the desktop meanwhile stays out of the file.
- The window has no title bar of Windows: `library/top.blood` tells Windows where the header can be dragged and where
  the keys are. A new button in the header must be in that sum (`headline`, `selection`), or a press on it drags.
- In full screen (`library/full.blood`) the toolkit takes the window's frame off, also for F11 on the list. While it
  is off (`is_bare`) `library/top.blood` leaves the window's edges and header alone. Pictures are made at most
  2560 x 1440 for it: larger ones take too long to copy.
- The clip beside the open one is the next of those the list shows (`beside` in `library/grid.blood`), and going there
  does not leave full screen: `open_item` with `stay`.
- A clip plays on while the window is dragged, resized or its menu is open. Windows runs a loop of its own for that,
  so it is started between two turns of the window's loop, and `library/drag.blood` draws from its timer.
- Windows' player has to be asked for a picture more often than every 25 ms or so, or it shows key frames only, one a
  second. The window asks at each refresh, which keeps the pictures even, and when it is late a task asks in its place
  (`win/pulse.blood`). A picture is never handed over from that task: that made them uneven. The open clip is sent to
  one place at a time (`go` in `library/state.blood`), and only the last place asked for counts.
- The toolkit also calls `draw` only to look what is under the pointer, and passes over most of it. Whatever `draw`
  reports counts only when the header was drawn (`Seen.free`).
- A window that was not in front for 30 s and has nothing to do gives its memory back once (`library/rest.blood`). The
  graphics driver keeps some 50 MB for it that is hardly used. Something new that goes on by itself belongs in
  `State.used`. Never do this in the recorder: what it needs must be there at once.
- Skimming (`library/skim.blood`) has a player and a task of its own, so the window never waits for it. It holds the
  file open only while the clip is pointed at, and lets go before one is renamed or deleted (`Lens.release`).
- The preview under Settings > Appearance (`library/preview.blood`) is a clip without a path or a player, drawn with the
  window's own timeline and keys. Nothing done to it may reach a clip, the settings or `cuts.json`. It is only there
  while its page is, and moves only after Play is pressed.
- A film that is being made is called `.new` until it is whole (`film_temp` in `library/files.blood`), never `.part`: the
  recorder finishes and files away every `Phial <time>.mp4.part` it finds at its start.
- Whatever is asked over a page goes in `State.asks`, or the keys of the page behind it still work.
- The list of clips draws and loads pictures only for what is on show, so it is as quick with thousands.
- What was read of the videos is kept for the next start of the window in `clips.json` and `others.json` in
  `%LOCALAPPDATA%\Phial` (`library/kept.blood`), so only new and changed files are opened. It is a copy and never the only
  place of anything: another build of the window, a damaged file or a video with another size or time is read again.
- Watchpoint is light, so no colour of words may be fixed: `bright`, `lit_ink`, `warning` and `gold` in place of white, red and
  gold. What lies on a picture or fills the screen is drawn with `Skin.Night` in its place (`card_picture`, `over_picture`,
  `draw`), which is never in the settings.
- Look: Astral by default (deep midnight `#060912`, sapphire `#4c7dff` accents), with Elderbloom (forest glass and pollen),
  Cloud (white milk and silver), Séance (green smoke over an occult city, brass), Flashpoint (graphite smoke and copper sparks),
  Rimebound (still blue ice), Liberty (black, amber and a street map), Watchpoint (the light one: white, ink, orange and blue facets) and classic Vial (near-black red) under Settings > Appearance. Glow stays small and only on what is on or matters
  most: wide halos band and look cheap. Nothing moves by itself, so an idle window is not redrawn. The default icon
  is a faceted crystal phial; the classic icon is a slim vial with a black cap.

| Folder | What it is |
| --- | --- |
| `clip` | Pure code with tests: the ring of encoded video, recordings, H.264/HEVC units, MP4, settings, what counts as a game |
| `win` | Win32, COM and WinRT from Blood. `sdk.blood` is generated by `tools/slots.c` |
| `recorder` | `Phial.exe`: always running; captures, encodes, saves, and sits by the clock |
| `library` | `PhialLibrary.exe`: the window, and with `look <file>` the look through one video. Its nine themes live in `skin.blood`, Watchpoint's timeline in `facets.blood`; its pages are in `view.blood`, searching and naming in `find_view.blood`, the signs on the timeline in `signs.blood`, the top of the window in `top.blood`, a clip in full screen in `full.blood`, the keys under a clip in `controls.blood`, what a key says when it is pointed at in `tips.blood`, the sample a theme is shown on in `preview.blood`. `drawn.blood` tests what is drawn and pressed without opening a window |
| `streamdeck` | `PhialDeck.exe` and the manifest: the Stream Deck plugin |
| `site` | Landing page (`site/public` and the WebGL2 Blood scene in `site/room`; still the legacy Vial scene until redesigned) |

From a script: `Phial.exe clip 30`, `Phial.exe screenshot`, `Phial.exe record` to start and stop, `Phial.exe mark`,
`Phial.exe quit`.

The window can upload a clip to YouTube. The engine is `library/youtube.blood`, with its pure parts and their
tests in `clip/youtube.blood`; what the window shows of it is in `library/upload.blood` and
`library/upload_view.blood`. The user brings their own key from Google, and Phial only asks for the right to
upload. The key and the sign-in are in `youtube.bin`, encrypted by Windows, never in `settings.json`. Nothing is
uploaded unless the user presses Upload, and every upload says who may see it (`Visibility`), which is Unlisted
each time the question opens.

The programs talk through window messages and a page of shared memory (`win/ipc.blood`). An installed
plugin can be older than the app, so keep the message numbers and the page's layout as they are; add at the end.

Kills and deaths come from the games themselves (`clip/marks.blood`, `clip/lol.blood`, `clip/wow.blood`). For Counter-Strike the
recorder puts `gamestate_integration_phial.cfg` in the game's `cfg` folder (with a persisted per-install `"auth"` token from
`gsi.token` beside `settings.json`, `win.gsi_token`) and listens on 127.0.0.1, port 47625
(`recorder/marks.blood`); to try it without the game, post reports like those in the tests of `clip/marks.blood` with that token in `"auth":{"token":"..."}`. League of Legends
is asked at `https://127.0.0.1:2999/liveclientdata/allgamedata` while a match is on (`recorder/lol.blood`), and also
tells of dragons, Baron, towers, inhibitors and the end. World of Warcraft is followed by tailing `Logs\WoWCombatLog*.txt`
beside the running game (`recorder/wow.blood`) in Retail format, for boss kills and wipes, Mythic+, Arena, deaths and PvP kills.

Dota 2 (`clip/dota.blood`) reports like Counter-Strike, to the same port, from a file in `game\dota\cfg\gamestate_integration`,
but only when it was started with `-gamestateintegration`. Rocket League (`clip/rocket.blood`, `recorder/rocket.blood`) has a
Stats API of its own: a socket on 127.0.0.1, port 49123, that sends JSON objects one after the other with nothing between
them, their `Data` as JSON in a string. It is off until `PacketSendRate` in the game's settings is more than 0; Phial sets 11 there, so
that it knows its own line and takes back no other. Goals are counted from the player's and the teams' counts, never from
`GoalScored`, which a replay sends again. Who only watches gets no marks. To try either without the game, post reports or serve
messages like those in the tests. Both games read their files when they start: one that says nothing for 90 s (`late_phase`
in `recorder/marks.blood`) is recorded as a whole, and its row in Settings > Games says what to do (`Quiet` on the shared page).

Games that tell nobody what happens in them are looked through once they are recorded ([how, and how to add one](docs/looking-through.md)). Overwatch is the only one so far
([what it finds and cannot do](docs/roadmap/overwatch.md)). It is off until switched on in the game's row in Settings > Games (`look_through` in the settings, by the keys in `clip/sights.blood`).
**Nothing is read while a game runs**, neither the game nor its picture; that is the owner's decision. `recorder/look.blood` finds videos of the last seven days that nobody looked
through, newest first, and starts `PhialLibrary.exe look <game> <file>` at idle priority for one at a time, only while no game runs and nothing is being recorded or saved, and ends it when a
game starts. It is a process of its own, so the recorder keeps none of its memory. The video is never changed: what was found is in `%LOCALAPPDATA%\Phial\seen`, in a file named after the
video's time and size (`clip/seen.blood`), which stay when it is renamed or moved, and `add_seen` in `library/looked.blood` puts it into the list's marks. Only the table in
`clip/sights.blood`, a reader and its line in `look_into` know which games these are. Raise a game's `version` there when its reader gets better. `tools/overwatch.py` reads as
`clip/overwatch.blood` does: keep the numbers in both alike, and compare them on real footage after any change. Keep recordings, labels, pictures and players' names out of this repository.

All of this is in the MP4 itself, in `moov/udta/vial`, with the
marks the user makes and the reactions heard, also those no clip was saved of.

How a match of League of Legends went (`clip/summary.blood`: champion, kills, deaths, assists, creeps, the result, build and runes) is
in `moov/udta/mtch` as JSON, in clips and recordings, and in a recording that grows as a piece of its own. The
window shows it in `library/match.blood`. Champion and item pictures are fetched from Riot's Data Dragon when they are
first needed and kept in `%LOCALAPPDATA%\Phial\art`. Data Dragon has no augments, so their icons are from CommunityDragon
(`augment_icon` in `library/league_names.blood` says which). They are Riot's: never put them in this repository. The
result may come from the live feed or the local match history. If neither reports it, leave it out.

League results can arrive after the MP4 closes. `recorder/lol.blood` reads the local client session and current
summoner, then checks that game's history for up to 90 seconds. Keep credentials and player identifiers out
of files and logs. `library/enriched.blood` merges cached totals from `win.match_path`: for the
list at the end of a scan (`add_results`, one look into the folder), on open, and every 2 s for the open recording and those
saved since the window was opened (`look_for_results`). What was queued for (`mode`, `lol_mode` in `clip/lol.blood`) is from the client's session, or from
the history. `library/ribbon.blood` shows the build, augments and Details. Refresh English names and the icons of augments and runes with
`py -3 tools/league_names.py` and check the item art patch in `library/match.blood`.

What the user says is no game is in `not_games` in the settings (`is_refused` in `clip/games.blood`): a program, or for
older clips the name they have. A program whose name comes from its window is in `moov/udta/prog` for that, only its
file name, never its path. The video task looks at the list as it goes, so a change does not start the ring again.

Auto clips (`clip/auto.blood`, `recorder/auto.blood`) save a moment of a game without being asked, and without a
sound: several kills in a row, a goal, a dragon, Baron or Roshan, or a reaction in the microphone or in voice chat. Why a clip was
saved is in `moov/udta/auto`. Nothing that is heard leaves the computer.

- Laughter is found by a small neural network, `clip/voice.blood`: EfficientAT's `mn04_as` (MIT), 750 KB. Phial
  fetches it to `%LOCALAPPDATA%\Phial\voice.bin` when the user turns this on, or takes one beside the program, and
  checks it against `clip.VOICE_MODEL_SHA256`. `python tools/efficientat.py` makes the file. Three quarters of each
  picture it sees were in the last one and are kept (`Spectrogram`), so whatever goes from `Voices.pcm` must go through
  `Voices.skip`, or be followed by `forget`. A faster layer must give the same numbers to the last bit.
- Yelling and hyped talk sound like plain speech to it, so `clip/raised.blood` finds those: it learns how loud and
  how high the microphone and voice chat usually are, each for itself, and tells how much of the last 5 s was above
  both. It needs some 5 s of talk first. `python tools/raised_voice.py <recording>` does the same; keep the numbers in both
  alike.
- Windows keeps only some 30 ms of another program's sound. So the sound task collects voice chat too, and the
  auto-clip task only thinks about it.

**Join into one video** in the right-click menu of two or more videos first opens a panel (`joining` in
`library/state.blood`, `library/join_view.blood`): the videos in the order they will play, oldest saved first, each
with its heading, game and kept length from `cuts.json` (what is kept is what joins), and together their length and
roughly the size. Small keys move a row up or down or leave it out; **Reverse order** turns the order around,
**Start over** brings back the first order, and with fewer than two left Join is dimmed and says why. Rows keep paths,
not places in the list, so a clip deleted, renamed or gone in a rescan leaves the panel and another is never joined in
its place.

With "Only while a key is held" on and a key chosen (`push_to_talk`, `talk_key` in the settings), the microphone is
heard only while that key is down and for 200 ms after: `clip/talk.blood` opens over 10 ms, holds the tail and closes
over 60 ms, and the recorder passes the microphone through it before mixing, for the waveform and for what auto clips
hear. The sound task reads the one key with `GetAsyncKeyState` as often as it comes by anyway, so no key is taken from
the game. A press counts from the look before it (`Talk.glance`), as the sound since then is still to come.

Programs can be left out of "Record what you hear" (`left_out` in the settings, `clip/programs.blood`, Settings > Audio).
With none left out the output is recorded as a whole, as before. Otherwise every other program has a listener of its own
(`recorder/programs.blood`), as Windows gives the sound of everything or of one process with all it started.
`programs_to_hear` picks the processes: each is heard once, and one that would bring a program that is left out is passed
over. Its task looks every 250 ms which programs have sound on the output Windows uses, and opens and closes the listeners;
the sound task takes what they heard every 8 ms with `try_with`, and looks for no `Echo`, as Phial's recorder is never one
of them. Windows' own sounds belong to no process and are missing then, which the page says. When one cannot be opened it
is a failure to tell, never a reason to record everything. Voice chat that is left out is not heard by auto clips either.

Settings > Games has "What Phial knows of your games": one row each for League of Legends, Counter-Strike 2,
Dota 2, Rocket League, World of Warcraft, Overwatch and every other game, with what is marked, what a recording follows and what it needs in the pure
table `clip/known.blood`. A row opens to short lines and the time the recorder last heard from that game in this run
(`HeardCs`, `HeardLol`, `HeardWow`, after `Troubles` on the shared page; `HeardTimes` says the recorder keeps them, so an
older recorder shows no line; `HeardDota` and `HeardRocket` came later and count when `Quiet` has `QUIET_KNOWN`). When WoW writes no log the row says what to do. `clip/known.blood`'s
test checks every kind of mark against what the parsers produce.

A recording from start to stop follows the ring to the disk (`recorder/tape.blood`, `clip/tape.blood`). It grows
as `Phial <time>.mp4.part` (or `.mkv.part`) in the clips folder, gets its index and its name at the end, and is finished at the
next start if Phial was killed. Unlike a clip's, its `moov` is last. As in a clip, the game and the microphone have
tracks of their own behind the mixed one, `Game` and `Voice`. Whether they do is settled when it starts: a microphone
that is turned on later is only in the mixed track, and one that is turned off leaves silence.
Silence that is filled in is beside the pictures of its time (`places` in `clip/tape.blood`), never at the end of the
file: Windows' player takes the film to be over when it goes there. Older recordings have it there, so the window goes
on when the player says so too soon (`resume_at` in `library/state.blood`).

One game can differ from the rest in `auto_record`, `auto_clip`, `microphone`, `auto_limit`, the replay length
`seconds`, resolution `height`, `fps`, bit rate `mbps` and codec `hevc`: a sparse profile in `profiles` of the
settings (`clip/profiles.blood`, `GameSettings`/`effective`/`effective_named`/`video_settings`). Missing is as
everywhere, and damaged values are clamped or dropped (`clean_profile`). A game is keyed by its program's file name in
small letters without `.exe` (`game_key`, `clip_game` in `clip/profiles.blood`), with WoW clients, League of Legends
and Counter-Strike recognised by their own rules, and `not_games` winning over any profile. The recorder resolves the
values once when the game or the settings change into `Control.game_settings` and lays them over the settings in
`Control.video` (`recorder/shared.blood`), never per frame and with `try_with`; before a game is known, listeners such
as Counter-Strike's run when `clip.wants_game_listener` is true for any profile. The video task keeps the resolved game
while its process runs even on the desktop, so alt-tabbing does not start a replay or recording again, and
`records_followed` goes by the settings of the game being recorded when the user looks at another one. The ring starts
again only when the resolved values really differ from those in use (`same_capture`/`ring_change`), and never while a
recording is open or a clip is being saved (`Control.saving`): the change waits for its turn, and a clip afterwards
holds only what the ring holds since then. The tray menu, `longest` for auto clips, the shared page's `ReplaySeconds`
and the library's performance and diagnostics use the replay length in force. On the game's page the new rows sit in
a group "Quality", each has a way back to Default, and the clip size estimate uses the values in force.

With "Only record while a game is running" (`only_games` in the settings, off at first) nothing is open while no game runs:
no graphics device, encoder, replay, microphone or sound (`Control.resting`, `wait_for_game` in `recorder/video.blood`,
`resting` in `recorder/sound.blood`). The video task then only looks which window is in use, four times a second. A
minimized game still counts, as its process runs (`nothing_to_record` in `recorder/shared.blood`), and after a game is
closed the recording goes on for as long as the replay reaches back, so its end can be clipped. Starting a recording by
hand wakes it on the desktop too, and screenshots open a device of their own. A clip asked for while it rests makes the
sound of an end, fails for who waits for an answer, and the window says why (`begin_clip`); it is no failure to keep in
`troubles.json`. The shared page says `STATE_WAITING`.

With "Record every game" (`auto_record`, off at first) Phial makes such a recording of each game on its own, from
its start until it is closed (League follows the game executable, Counter-Strike, Dota 2 and Rocket League follow live matches and WoW follows logged encounters, Mythic+ and Arena) (`clip/session.blood`, `follow_game` in `recorder/main.blood`).
A game that closes within 10 s was a launcher's splash and leaves no file, but it is shown as recording from the first
moment (`Control.soon`), and stopping it then means that this game is not recorded. Stars are in
`stars.json` beside the settings, by folder and file name, so they survive a move of all clips. The name the user
gives a clip is its file's name. Without one the window heads it with what is known of it (`library/heading.blood`),
and the file keeps its name.

Other folders (`other_folders` in the settings, `clip/folders.blood`, `scan_others` in `library/files.blood`) show
videos of other programs in place beside Phial's own. Empty, repeated, nested or more than 8 folders are refused with
the reason in the status line (`folder_add`); paths compare without case, slash direction or a trailing slash
(`norm_path`). Their own task (`other_work` in `library/worker.blood`) scans up to two subfolders deep, skips
hidden/system folders and links or junctions, keeps each folder's video count (None when it cannot be read), and
drops a video byte-for-byte the same as an own clip by size then a cached digest. Videos that did not change are not
opened again (`Known`), and the trims of clips there are kept while their folder cannot be read (`is_unread`). Phial's own clips are listed first
while that task is still going, so a slow, missing or offline folder never holds it up or empties it. A clip from
another folder has no invented events, matches or results: its game is its first subfolder's name or `Videos`. Its
star is kept under its whole path (`star_key_other`), so another folder's file of the same name never shares it.
Trimming one saves into its game folder in Phial's own clips folder, never the other folder; `clip/storage.blood`,
`refresh_storage` and `recorder/tidy.blood` never count or clean its files.

Tags are in `tags.json` beside the settings, by the same folder and file name (`clip/tags.blood`, `win/identity.blood`),
so they survive renaming a clip and moving all clips, and go with a clip that is deleted. A missing `tags.json` reads as no tags; one that
cannot be read is kept as it is, said once, and never overwritten with an empty one. A tag is trimmed, has single
spaces, 1 to 24 characters, no comma, is compared without ASCII case and shown as first typed; a clip has at most 8
and Phial at most 40 in all. The right-click menu of a clip and of a selection offer "Tags…", which shows the tags
that exist, most used first, as on, partly on or off, and takes a new one typed in its field. The list can be narrowed
by one tag when there is any, search finds tags by how their words start, and an open clip shows its tags small in its
header. A tagged automatic recording is safe like a starred one, and `recorder/tidy.blood` deletes nothing when the
stars or the tags cannot be read.

Right-click an auto clip saved for laughter or yelling to say **Good pick** or **False alarm**; the chosen one has a
check mark, and choosing it again takes it back. The answers are in `picks.json` beside the settings
(`clip/picks.blood`, `win/identity.blood`), by the clip's star key with the kind of reaction, the answer and the time,
never sound, words or other paths. A renamed clip keeps its pick; a deleted clip stays in the count without its key.
Settings > Automatic > Auto clips shows the tally from 5 answers, such as "Of 23 reaction clips you judged, 17 were
good: 9 of 10 laughter, 8 of 13 yelling.", and from 10 answers offers a key that lowers `auto_sensitivity` one step
when more than half of one kind (of at least 5) were false alarms since it was last changed (`settled`); nothing changes until it is pressed. Lower sensitivity makes both
laughter and yelling rarer (`voice_thresholds` and `raised_thresholds` in `clip/auto.blood`). Picks stay local; Copy
diagnostics has only their counts and crash reports have none.

With the list grouped "By session", the right-click menu of a clip offers "Start session here" (not for the first
clip of a session), "Join session before" (when the session before it in time is of the same game) and "Undo session
changes" (when the session was changed by hand); "By day" offers none. These decisions are in `sessions.json` beside
the settings, by the same key as stars and tags (`clip/evenings.blood`, `SessionEdit`): a session starts at this clip,
or none starts there. They follow a rename and a move of all clips, go with a deleted clip, and are left alone and said
once when the file cannot be read. Deleting a clip in Phial hands its decision to the next newer clip of the session
(`pass_session_edits`). One about a clip that went another way does nothing and stays: its folder may only be away.
A narrowed list keeps the sessions of the whole one (`shown_session_edits`) and offers none of the three.

The pages of Settings are the `TAB_` numbers in `library/state.blood`. Each fits a window without scrolling as long as nothing on
it is opened: what is seldom changed is under one line (`fold_row` in `library/view.blood`, `Fold`, `unfolded`) that says how
it is set now, so a setting is out of the way but never hidden. A new setting that few change goes under such a line, and
into the words that line says. What is wrong, such as a graphics card that is gone, is said in the shut line too.

Settings > Files > On the disk says what Phial's files take, what is safe, what the next clean-up would delete,
and how fast they are kept. `going` and `growth` in `clip/storage.blood` are pure: `going` uses the same
eligibility, cap and order as `recorder/tidy.blood`, and `growth` counts what was kept in the last 28 days a week,
or over the history there is when it is shorter. Automatic recordings that a limit cleans up count only up to that
limit; under seven days of history or 1 GB a week says nothing; more than a year says so; under a week is shown in
the warning colour. The line says "you keep about", never "you record", because files deleted since are unknown, and
it never promises a date. `Show them` goes to the list narrowed to `Narrow.going`, worked out again from
`clip.storage` on every change and never from an old copy: starring, tagging or renaming one leaves the list. Escape,
`Show all` and Show everything clear it; searching, game, tag, kinds, Settings and back, rescanning and deleting keep
it. The window works from its list and tidy from the disk. Both count the recording that is growing (`growing`), the
window as large as it was when it last worked this out.

The right-click menu of one video has its ways to save a copy (upright, covered, slow, sound levels, smaller, highlights,
picture) behind "Save a copy", which opens them beside the menu (`copies` in `Menu`, `aside` in `menu`). A new way to
save a copy goes there. The menu does not move for it, and `rows`, `above` and `copies` count what is drawn. What is
said below to be in the menu of one video is there.

"Cover parts" in the right-click menu of a video, and on its page where "Save upright" is, opens cover mode. Dragging
on the picture places up to four solid black rectangles (`Cover` in `clip/cover.blood`), kept as fractions of the
picture, at least 2 % on either side; they can be moved, resized at the lower right corner and removed with their x.
Saving writes `<name> (covered).mp4` beside it (or in `save_folder` for another folder), keeping the trim and the
sounds kept. `win/transcode.blood` paints the rectangles after scaling and before the encoder, fails rather than write
an uncovered frame (so it asks for a `shape`, which makes each picture one of our own), and the file shares `upright_layout` and `upright_movie` so it is listed and keeps what is known
like an upright clip. The original is never changed and rectangles are not kept when the mode is left.

"Save upright" has two ways: "Fill" cuts a 1080 × 1920 frame from the width, with its focus dragged as before, and
"Whole picture" keeps the full width in the middle of the 1080 × 1920 frame and puts the same picture above and below
it, enlarged to fill, blurred by scaling it down to 64 pixels high, softening that and scaling it up again, and darkened (`whole_frame` and
`whole_nv12` in `clip/upright.blood`). The choice is shown only when the picture is wider than 9:16 and has sides to
cut; upright or taller pictures have no choice. The window opens on Fill, the preview of Whole picture shows the 9:16
canvas with the picture in its place and dark bands around it (not the soft blur), and only Fill drags its frame.
Fill keeps the sizes, cut and bitrate it had, and the middle of Whole picture is copied as the source has it, so its
colours do not change (`Shape.Whole` in `win/transcode.blood`, `export_upright` in `library/files.blood`).

"Slow motion…" in the right-click menu of the open clip asks "Half speed" or "Quarter speed" and shows the length of
the copy, how many pictures a second it will show (and says when it will stutter) and how long before the trim it starts,
without sound. The copy is of the kept trim and starts at its key frame, as a saved trim does. The frames are not
encoded again: only their times in the MP4 or MKV are stretched (`clip/slow.blood`, `export_slow` in
`library/files.blood`), so H.264 and HEVC, MP4 and MKV, B-frames and uneven frame rates keep their pictures. Marks,
notes and an auto clip's moment move with them; the waveform is left out. The copy is `<name> slow` beside the clip
(numbered when taken) or in `save_folder` for another folder, written as `.new` first in the worker with the export
strip and Cancel, and the original is never changed. B-frames of another program's MP4 are kept with their showing
offset; a cut drops only what is stored after the last picture that shows (`clip/mp4.blood`), and joining encodes them.

"Make smaller" in the right-click menu of one or several videos asks "Half the size", "A quarter", or "1080p" when
one is over 1080p, with what all the copies will take together from the bytes the list knows. `clip/smaller.blood`
sets the rate from the bytes, length and sound's share, never above the original, and steps the picture down through
1440p, 1080p and 720p in its own shape when it falls under 0.03 bits per pixel per frame (about 3.7 Mbps at 1080p60).
The worker writes each copy one after the other through `win/transcode.blood` with the whole picture as a `Fit`,
H.264/AAC in an MP4, keeping the mixed sound and the marks, match, game and auto note like an upright clip, as
`<name> (smaller).mp4` (numbered) beside it or in `save_folder` for another folder. Only temporary files of its own
are removed: a copy less than a tenth smaller goes with "Already as small as it gets", and one that ends before its
original does is not kept, as the original may be deleted for it. Several show the strip
"Making smaller, 2 of 5 · 40%" by length, Cancel keeps what is finished, one failure does not stop the rest, and no
room for the copies with 1 GB spare is said before starting. A film of another program has its size and length asked
of Media Foundation's source reader (`win.video_info`) when Phial cannot read it.

The encoder puts the pictures of every copy on an even grid of the rate it is given. So that rate is the usual one above
the middle gap between pictures (`frame_duration`, `clip.usual_rate`), never the average: 58 for a film of 60 drops one
picture in thirty.

**Save picture** is in the right-click menu of the open clip, on its page only, and on `S` on its page and in full screen
(`P` goes to the previous moment). It saves the picture on show, at the film's own size, as a PNG in the folder of that
game's screenshots, or `save_folder` for a clip of another folder (`picture_path`, `clip.stamped_name`); a taken name gets
a number, it is written as `.part` and renamed when whole, and the message says "Saved the picture" or why not. The time
is not `o.at` or where a seek is headed, but what the player said of the picture it last handed over (`Player.shown`).
The picture is the last one that began by then (`win.frame_at`). Do not look for the one most like it: in a scene that
hardly moves that found one up to 100 pictures off. To check it, use a film in which nothing moves but the number of
the picture.

- `blood check --all-errors`, `blood test clip` (also `win`, `recorder`, `library`, `streamdeck`)
- `blood build recorder.main -o out/Phial.exe --release`, then `python tools/finish.py out/Phial.exe Phial 0.1.0`.
  Without the second step the program has a console and no icon.
- Icons: `assets/render/astral.png` & `astral-cutout.png` (and classic `scene.png` & `cutout.png` from `tools/vial.py`), then
  `python tools/icon.py` cuts every icon (`assets/phial.ico`, tray, Stream Deck, and `recorder/icons.blood` + `library/icons.blood`), and `python tools/skin.py` makes the Astral energy and blood textures (`library/pictures.blood`). Regenerate the Astral timeline loop with `uv run --with numpy --with pillow python tools/mist.py` (writes `library/mist.blood`). Regenerate the loops, fills and icons of the themes after Astral and Vial with `uv run --with numpy --with pillow python tools/elixirs.py`; Séance, Flashpoint and Rimebound are painted in `tools/game_elixirs.py`, from the bottles, skyline and ice in `assets/render`. Liberty uses a scrolling street panorama and stencil bottle in `tools/liberty.py`, with no mist frames. Watchpoint has only a bottle, `tools/watchpoint.py`. Sounds: `python tools/sound.py`, which names its CC0 sources.
- The site: `bash site/build.sh`, serve `site/public`, look, then `vercel deploy --prod` in `site`. `/?still` draws one moment
  without the words.
- Built with Blood 0.0.30, pinned by `toolchain` in `workspace.blood`: an older `blood` on the PATH switches to it by itself once
  it is installed. The site's room is no part of the workspace and takes the one on the PATH; it passes its check with both. Blood is
  before 1.0 and changes often; expect to fix things when moving to a newer one. After changing the pin run `blood pkg update`.
  `blood rewrite` does not run on Windows. What compiles can still behave differently, so for the next one:
  - Read what the toolkit's `win/shell_win.c` now does with every message that `library/mouse.blood`, `full.blood`, `drag.blood`
    and `top.blood` touch. `library/mouse_tests.blood` sends such messages to a window nobody sees, with a stand-in for the
    toolkit behind it, so it cannot tell when the toolkit itself begins to do what Phial already does.
  - The wheel, the right and the middle button and the leaving pointer are the toolkit's since 0.0.30. It moves 100 points a
    notch at Windows' usual setting, and Phial must not make that more. Phial's own menu opens when the right button is let
    go (`right_click`), so nothing may use the toolkit's `on_right_click`, and an `on_input` that takes `.Down` or `.Up` asks
    for the button first.
  - It asks Windows only once to tell when the pointer leaves, and puts out what is lit when it does. Going from the page to
    the window's keys counts as leaving, so `top_proc` keeps that from it and asks at every move itself.
  - It gives the window the program's icon again on a screen of another scale; `keeping_icons` puts back that of the look.
  - `Scroll` and `List` keep `border_w` free at each side. None of Phial's has a border.
  - `v.scroll` glides for a notch of the wheel. The lists that take the wheel themselves (clips, join, recap, moments) move in steps.
  - A `for` over what a call returns only borrows: bind it with `let` and go through `move` to take its parts.

## Roadmap work

The [roadmap](docs/roadmap/roadmap.md) describes proposed behavior. What is there of it so far:

- **File formats** (`file_format` in the settings, `clip.Container`): hybrid MP4 unless another was chosen. After any change
  to one run `python tools/hybrid.py`, which needs ffmpeg and opens no window. Finishing and mending are one code for all.
- **Hybrid MP4**: the same pieces as a classic recording, but each is a fragment that others can play, and what only Phial
  reads is in `free` boxes. At the end 16 bytes become an `mdat` around all of it, in front of an ordinary index.
- **Join clips** (`clip/join.blood`, `clip/fit.blood`, `export_join` in `library/files.blood`): the join panel
  (`library/join_view.blood`, `joining` in `library/state.blood`) lists selected videos oldest saved first with their
  kept trims from `cuts.json`; rows move up or down, leave out, turn around or start over, keeping paths. They join in
  the chosen order, at most 50 at a time and with screenshots left out.
  With the same picture (codec, size and `config`) and sound layout (tracks, names, rate, channels and `config`), chunks
  are copied from their own files without encoding; if only the number of sound tracks differs, the mixed track alone is
  kept. Otherwise each part is encoded through `win/transcode.blood` to one H.264 size (the largest, in its own shape at
  most 2560 × 1440 or 1440 × 2560, even) and frame rate (the highest, at most 60), other shapes fitted inside with black bars (`clip/fit.blood`) and AAC
  mixed sound, then joined the same way. Marks, notes and the waveform move with their parts; place, match summary and
  program stay only when every clip agrees, and the result is never an automatic recording. It is saved as
  `<first> joined.mp4` (or `.mkv` when every input is MKV and nothing was encoded), under a temporary name and renamed
  when whole, with the shared export strip and Cancel, a disk room check, and no source ever changed. A join whose first
  clip is from another folder is saved in Phial's own (`save_folder`). A named join writes its name `.mp4` instead; each
  file's index is read once and opened once even when several ranges come from it, and ranges of one file that touch
  once moved to their key frames are merged so no second is shown twice.
- **Recap of a day** (`clip/recap.blood`, `library/recap_view.blood`, `export_join` in `library/files.blood`): a day heading
  with at least two moments offers a quiet `Recap` key, worked out from the list when it changes and never while it is drawn.
  The panel picks 1 minute, 2 minutes (at first), 5 minutes or everything from a recording's `clip.highlights` ranges and
  saved clips with their kept trims, leaving out screenshots, other folders and Phial's own exports while their originals
  are there. `settle` shows no second twice, by the times of day: a clip in a recording's range counts once, and clips that
  overlap give up only what they share, so the end a clip was saved for stays. The length cuts no moment and passes over
  one that is too long. Ties are settled the same way every time, at most 50 are kept, and it saves through the join export as `Recap <yyyy-mm-dd>.mp4` in `Recap` under Phial's own clips folder.
- **MP4s of other programs** (`clip.parse`): their chunks need not start at key frames. `parse` takes them apart at every
  key frame and marks those that start without one (`Chunk.mid`); only the others are cut at or listed as key frames.
  Pictures in another order than shown keep their showing offset (`Sample.offset`), and are cut after their whole group.
  Other sound than AAC of 1024 is refused.
- **Graphics card** (`gpu_adapter`, `win/adapters.blood`): remembered by name and hardware numbers, never by its place in
  the list. A missing one never stops the recorder: it takes the automatic one, and the settings say so. A change waits
  until the recordings that are open are finished. A display that a program made up, as streaming programs do, has the name
  and numbers of the card that draws for it and is left out (`only_shows`).
- **MKV** (`clip/mkv.blood`): for recordings and for clips. Frames of all streams are in the order of their time, a cluster
  for each picture group, so a group waits in memory for the sound beside it. In a `Void` at the end is the same `moov` as
  an MP4 has, with where each frame is (`plac`): so the window lists, trims and exports an MKV with the code for MP4s.
  What is trimmed from an MKV is one; Discord gets an MP4. An MKV of another program is listed and played, not trimmed.
- **Sounds in Windows' player**: it lists those of an MP4 from the last to the first, and those of an MKV as they are
  (`listed_at` in `win/player.blood`, `as_in_file` in `win/transcode.blood`). The converter in `win/transcode.blood`
  makes Discord exports and upright 1080 × 1920 clips, whose scaling, cutting and bitrate are in `clip/upright.blood`.
- **Crashes**: a Blood program catches its own crash, says so where a program with a window has nothing, and ends, so
  Windows' log stays empty. `win.keep_faults` gives each program a small file for it at the start, in
  `%LOCALAPPDATA%\Phial\crashes` (`win/faults.blood`, read by `clip/faults.blood`). What Windows had to end itself is
  still in its log (`win/incidents.blood`). The library tells of a new one once (`library/diagnostics.blood`;
  `crash_seen` in the settings is a time of day).
- **Crash reports** (`library/reports.blood`, `clip/sentry.blood`): sent to Sentry, in the EU, only after Send report or
  with "Send crash reports automatically" on (`crash_reports` in the settings, `clip.Preference`), and then only for
  crashes after that. What is sent is what `Report.text` shows, so a new field goes in both. The key in the source can
  only send. Sending uses no SDK, and the recorder has no part in it. Keep paths, raw errors, window titles, the text
  behind a failure and device identifiers out of reports.
- **Last failures** (`clip/troubles.blood`, `troubles.json` beside the settings, `library/performance.blood`): failures
  to save a clip, screenshot or recording, capture or sound are kept at most 20, newest first, with their time, kind,
  reason and game, but never a whole path, a window title or what the user typed. The same failure within 60 s counts up.
  Only a task that can wait writes the file, never the video or sound task (`try_with`); a failure to write is silent.
  One that lasts is said once (`tell_once`), as the video task tries again every 3 s.
  The Performance page reads it when opened and when the recorder's `Trouble` or `Troubles` count changes, shows the last
  7 days (three at first, with Show all when more) with Clear and at most one key that helps, and Copy diagnostics lists
  only kind, time and count.

## Builds to try

In Phial, "Offer builds that are not released yet" (Settings > About) shows the page Builds: the released Phial, one
build for each open pull request under its title, and `main`. Picking one swaps it in with Velopack, older or newer,
so hotkeys and the Stream Deck go on working. `bash tools/dev.sh` publishes the branch that is checked out: the
files are in one GitHub prerelease, `dev`, with the list `dev.json`, which keeps a copy that looks for updates from
seeing them.

A dev build has `dev.json` beside its programs, and because of it keeps settings in `%APPDATA%\Phial Dev` and clips in
`Videos\Phial Dev` (`win/identity.blood`). **It must never write to the released Phial's.** It starts with a copy of
its settings.

## Trying it out

The owner may be using this computer. Before anything that opens a window, moves the pointer, fills the processor or
quits their Phial, ask whether it is free ("Testing" in phial-change).

Put a file `dev.json` with `{}` in `out`, and what you build there is a dev build, with settings and clips apart
from an installed Phial's. One recorder runs per user, also from another worktree, so quit the running one first
(`out/Phial.exe quit`). Dev copies share `%APPDATA%\Phial Dev`: put a `folder` of your own in its `settings.json`, and
afterwards leave it as it was. With `"autostart": true` a test copy starts with Windows.
