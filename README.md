<p align="center">
  <img src="assets/hero.png" alt="Phial — Lightweight Windows clip recorder" width="760">
</p>

<p align="center">
  <a href="https://github.com/stefvvn/phial/releases/latest/download/Phial-Setup.exe">
    <img src="assets/download.svg" alt="Download for Windows" height="52">
  </a>
</p>

<p align="center">
  <sub>Windows 10 &amp; 11 · <a href="https://github.com/stefvvn/phial/releases">Releases</a> · Fork of <a href="https://github.com/bentsignal/vial">Vial</a>, adjusted for my personal use case</sub>
</p>

---

## Added since forking

- **Welcome page**: a new install starts on one short page with the clip hotkey, recommended Light, Good or Best quality with clip size and replay memory, the clips folder and free space, microphone and startup switches, privacy, and folders from Medal, Outplayed, NVIDIA or Xbox Game Bar; existing settings never see it
- **Performance**: Settings > Recording shows what the recorder and the library take of memory and processor, how much replay is held, how fast a recording is written and what the last Discord export took. `Measure 60 s` draws it over a minute. Nothing is measured while the page is closed
- **What went wrong**: Settings > Recording > Performance remembers the last 20 failures from the last 7 days (clip, screenshot, recording, capture or sound) with when, the game, the reason and how often, a key that helps when one does, and Clear; they are in `troubles.json` beside the settings, without whole paths
- **Only while a game runs** (Settings > Recording): without a game Phial records nothing, turns the microphone off and gives the memory back. The end of a game can still be clipped after it closes
- **Recording controls**: pick a quality, or open **Video details** for resolution, FPS, bitrate, graphics card, codec and file format; the line says how they are set, and a quality leaves the last three as they are
- **File format** (Settings > Recording): **Hybrid MP4**, an ordinary MP4 that other players can open even if the computer goes off while recording; **MP4**, which Phial repairs itself then; or **MKV**, for recordings and clips alike
- **Other folders** (Settings > Files): add folders from Medal, Outplayed or plain video folders and their `.mp4` and `.mkv` videos, also one or two subfolders deep, appear beside your clips. Phial reads them in place: duplicates of your own clips show once, trimming saves into your clips folder, and Phial never changes or deletes their files on its own
- **Local diagnostics**: after a crash the library says so once, quietly, with a report you can read, save, and send with `Send report`. It says what crashed, where in Phial, and the recording settings: no clips, no names of files or windows. Sending on its own is off until you turn it on under Settings > About
- **Phial rebrand & Astral theme**: new default Astral theme, magical energy texture, faceted crystal app & Stream Deck icons, and Astral Starlight Chime sounds, with live theme switching under Settings > Appearance
- **Copy for Discord**: one-click size-targeted GPU H.264/AAC export (`10 MB` / `50 MB` / `100 MB` limit, lossless fast-path when small enough) straight to the clipboard for `Ctrl+V`. For long recordings, **Frame 30 s** selects a range around the playhead first.
- **Make smaller**: right-click one video (under **Save a copy**) or several to save H.264/AAC copies at half size, a quarter or 1080p beside them, leaving the originals untouched
- **Slow motion**: right-click an open clip and choose **Save a copy** to save its trimmed part at half or quarter speed without sound, keeping every picture as it is and writing `<name> slow` beside it
- **Sound levels**: under **Save a copy** too, for a clip that keeps the game and the microphone apart, make either louder or quieter, from 0 % to 200 %, in a new copy
- **Upright clips**: save the trimmed part of a clip as a 1080 × 1920 MP4 for YouTube Shorts and TikTok, with **Fill** (drag the frame to choose which part of the width is kept) or **Whole picture** (the full width in the middle with a soft dark copy above and below), keeping only the sounds that are on.
- **Join clips**: select two or more videos in the list, right-click and choose **Join into one video**. A panel lists them in the order they will play, oldest saved first and with their kept trims; move a row up or down, leave some out, pick **Reverse order**, or **Start over**, then press **Join** to save one new clip beside the first. It copies without encoding when they match, and otherwise fits each to the same size with black bars instead of stretching.
- **Daily recap**: each day with at least two moments offers a quiet **Recap** key in its heading; pick 1, 2, 5 minutes or everything, uncheck what to leave out, and save it as `Recap 2026-12-30.mp4` in a `Recap` folder in your clips folder.
- **Player review controls**: playback speed (`0.25×` / `0.5×` / `1×` / `2×`), frame-stepping (`,` / `.`), trim-range loop (`l`), four marker styles and major moment navigation (`P` / `N`), which names the moment you land on. Rest the pointer on a key to see what it does and its shortcut
- **Cover parts**: draw up to four solid black rectangles over a clip (move, resize or remove them) and save a covered copy beside it, leaving the original and unkept sounds untouched.
- **Save picture**: on an open clip, press `S` or right-click and choose **Save a copy**, **Save picture** to save the picture on show as a PNG in the clip's full size, beside that game's screenshots
- **Highlights**: on a long recording, one key (`H`) plays only its best moments back to back in the existing player, and its tip says how long they are. **Save highlights** writes them as one new clip beside it, without encoding again. **Moments** lists every moment of the recording, to pick which ones are watched or saved
- **Full screen**: the button at the end of the player, a double-click on the picture, `f` or `F11`. The controls hide while nothing is touched, and `Esc` goes back.
- **Next and previous clip**: arrows at the sides of the picture, `Page Down` and `Page Up`, or `Ctrl` with the arrow keys, also in full screen. They stay within what you searched for, and after deleting a clip the next one opens.
- **Skim through a clip in the list**: move the pointer across its picture. Only the clip you point at is opened for it. Pointing at the timeline of an open clip shows that place in a small picture above it.
- **Auto clips**: automatic clips for kills, objectives, laughter, and excitement, detected locally
- **Reaction feedback**: right-click an auto clip saved for laughter or yelling to mark it **Good pick** or **False alarm**, see how often each kind was right under Settings > Automatic, and lower the sensitivity one step when most were false alarms; kept locally in `picks.json` beside the settings
- **League of Legends**: timeline marks for kills and objectives, plus a compact match summary with a clickable item build, runes and post-game stats when available
- **World of Warcraft**: timeline marks, named boss/event signs, encounter & Mythic+ summary cards, auto clips from `/combatlog` (all WoW flavors), and a quiet `/combatlog` reminder in Settings
- **Dota 2**: timeline marks for kills, assists, deaths, Roshan and the result, and auto clips from a triple kill up. Dota has to be started with `-gamestateintegration` (in Steam: right-click it, Properties, Launch Options)
- **Rocket League**: timeline marks for goals, assists, saves, demolitions and the result, and auto clips of your goals, hat tricks, overtime goals and epic saves. Phial turns on the game's own match reports in its settings, which it reads when it starts
- **What Phial knows of your games** (Settings > Games): one row each for League of Legends, Counter-Strike 2, Dota 2, Rocket League, World of Warcraft and every other game, showing what is marked, what a recording follows, what it needs and when the recorder last heard from it
- **Celestial Mist**: sapphire clouds and drifting stardust follow playback on the Astral timeline and freeze when paused. Elderbloom carries golden pollen and fern fronds through emerald glass. Cloud has cool white milk, a pearl stopper and dark waveforms over the played part. Séance has a watchful eye in green smoke over a noir skyline, Flashpoint sends copper sparks up through graphite smoke, and Rimebound is still blue ice with a slow reflection. Liberty pairs flat black controls with amber highlights and a monochrome New York street grid that scrolls with playback. Watchpoint is the light one: white keys, orange actions, leaning blue tabs, and a timeline of royal blue facets that glow orange behind the needle. Classic Vial keeps its crimson flow.
- **Theme preview**: under Settings > Appearance, a sample clip shows the picked theme and marker style on a card, buttons and a timeline you can play, drag and trim
- **Audio waveform on the timeline**: dual-channel Game + Voice/Mic peak waveform inside the trim bar (stored in `moov/udta/wave`, with background decoding for older clips)
- **Automatic game recording**: follow the League game window, live Counter-Strike, Dota 2 and Rocket League matches, WoW encounters, Mythic+ and Arena, or other games from launch to close with a disk-aware space cap (`Auto` mode, protected free-space floor, and Settings headroom meter)
- **On the disk**: a view in Settings > Files of what Phial's files take by game, how much is safe, what the automatic clean-up would remove next with **Show them** to narrow the list to those files and star, tag or rename one to keep it, and how fast the disk fills at the rate from the last 28 days
- **Settings for each game**: one game can differ from the rest in automatic recording, auto clips, the microphone, how many auto clips it keeps, how far back the replay goes, resolution, FPS, bitrate and video codec, under Settings > Games
- **Separate audio tracks & mic volume**: keep game and microphone on separate tracks, with adjustable mic volume
- **Choose what you hear**: under Settings > Audio, **Programs** lists what plays sound, each with a switch, so Spotify or Discord stays out of your clips while the game stays in
- **Push to talk**: under Settings > Audio, the microphone is recorded only while a held key is down and for a moment after, and the key still reaches the game
- **Not a game**: right-click a clip of a player or another program that Phial took for a game, and it is recorded as the desktop from then on. Settings lists what you picked.
- **Clips that say what they are**: until you name one, it is headed with what happened and where, such as *Triple kill · Mirage* or *Dragon steal · Ahri*. The files keep their names.
- **Search, stars, and renaming** in the clip library: find clips by name, game (`cs2`, `lol`), day (`dec 24`, `yesterday`), or what happened
- **Tags**: right-click a clip or select several to give them short tags, find them by tag or by how a tag's words start, narrow the list by a tag, and keep tagged automatic recordings out of the clean-up
- **Group clips by session**: switch between by day and by session in the header to group one stretch of playing a game, with its clips, recordings, screenshots and match results
- **Edit sessions**: while grouped by session, right-click a clip to start a new session there, join it with the session before of the same game, or undo the changes
- **YouTube uploads**: direct uploads using your own Google OAuth Desktop key
- **Fork builds & updates**: standalone installer (`Phial-Setup.exe`, unsigned) and updates from this repository

## Reviewing a League recording

Enable game events or automatic recording before the match. The recording is headed with the kind of match, such as *ARAM Mayhem* or *Ranked Solo*; older ones only when it can be told from what they hold. Open a recording and click a timed item to jump to when it first appeared in your inventory. Times follow the game clock and are approximate. Items already owned when Phial joins late may have no timestamp.

**Details** turns the summary over in its place, so the video stays in view. It shows your runes with their icons, the length of the match and, when the League client supplies them, your share of the team's damage, healing, mitigation and gold. Arena and ARAM Mayhem picks get an extra row with their icons when the client reports augments.

Phial reads the game and desktop client on this computer. It uses no Riot web API key. The live build and runes travel with the MP4. Final stats can arrive after the file closes, so Phial keeps them separately in `%LOCALAPPDATA%\Phial\matches`. They appear by themselves, in the list and in a recording that is already open. Older recordings and copies on other computers show what is available in the file. Artwork, also of runes, is downloaded from Riot, and augment icons from [CommunityDragon](https://communitydragon.org), which has the League client's own files. Both are cached locally. Without them the names are shown alone.

Check for updates under **Settings → About**.

Phial is not endorsed by Riot Games and does not reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
