<p align="center">
  <img src="assets/hero.png" alt="Phial: lightweight clip recorder for Windows" width="760">
</p>

<p align="center">
  <a href="https://github.com/stefvvn/phial/releases/latest/download/Phial-Setup.exe">
    <img src="assets/download.svg" alt="Download for Windows" height="52">
  </a>
</p>

<p align="center">
  <sub>Windows 10 &amp; 11 · <a href="https://github.com/stefvvn/phial/releases">Releases</a> · <a href="docs/features.md">All features</a> · Fork of <a href="https://github.com/bentsignal/vial">Vial</a></sub>
</p>

<p align="center">
  <img src="docs/images/library.webp" alt="The clip library: clips grouped by day, each named after what happened in it" width="900">
</p>

Phial keeps the last two minutes of your screen and sound in memory. When something worth keeping happens, press `Alt` `F6` and the last 30 seconds are saved as an MP4. Both lengths can be changed.

It can also record whole games from start to finish, or save a clip by itself when you get a few kills in a row or start laughing. Both are off until you turn them on.

It is a small native program, written in [Blood](https://blood-lang.org), and light enough to leave running all day. There is no account, and clips stay on your computer unless you upload them.

The installer is 20 MB. It isn't signed, so Windows may ask whether you really want to run it.

## Editing a clip

<p align="center">
  <img src="docs/images/clip.webp" alt="An open clip with its kills marked on the timeline and 20 seconds selected" width="900">
</p>

In the games below, kills and goals show up as marks on the timeline, so you can find the moment without scrubbing. Drag the two ends to trim. From there you can save the clip, copy it small enough for Discord, or upload it to YouTube.

<p align="center">
  <img src="docs/images/timeline.webp" alt="The timeline playing: blue mist fills it up to the needle" width="900">
</p>

<table>
  <tr>
    <td width="50%"><img src="docs/images/moments.webp" alt="The moments of a 24 minute recording, to pick from"></td>
    <td width="50%"><img src="docs/images/upright.webp" alt="A tall frame over a clip, showing the part to keep"></td>
  </tr>
  <tr>
    <td>Moments lists what happened in a long recording. Pick the ones you want and save them as one video.</td>
    <td>Save upright cuts a clip for Shorts and TikTok. You choose which part of the picture stays.</td>
  </tr>
</table>

The game and your microphone are kept on separate tracks, so you can mute either one later. You can also leave programs like Spotify out of your clips altogether. The rest, from joining clips to the Stream Deck plugin, is in the [full list](docs/features.md).

## Games

You can clip and record any game. For these, Phial also knows what happened:

| Game | What gets marked |
| --- | --- |
| **League of Legends** | Kills, deaths, objectives and the result, with build and runes |
| **Counter-Strike 2** | Kills, headshots, assists, deaths |
| **Dota 2** | Kills, deaths, Roshan and the result |
| **Rocket League** | Goals, saves, assists and the result |
| **World of Warcraft** | Bosses, Mythic+, Arena, deaths, PvP kills |

Two of them need a hand. Start Dota 2 with the launch option `-gamestateintegration`, and type `/combatlog` in World of Warcraft.

## Themes

There are nine, including one light one.

<p align="center">
  <img src="docs/images/themes.webp" alt="The same sample clip in Astral, Vial, Elderbloom, Cloud, Séance, Flashpoint, Rimebound, Liberty and Watchpoint" width="900">
</p>

## Hotkeys

| Keys | What they do |
| --- | --- |
| `Alt` `F6` | Save the last 30 seconds |
| `Alt` `F7` | Screenshot |
| `Alt` `F8` | Start or stop recording |
| `Alt` `F5` | Mark this moment |

You can change all of them in Settings.

---

<sub>The games in these pictures are made up. Phial is not endorsed by Riot Games and does not reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games and all associated properties are trademarks or registered trademarks of Riot Games, Inc.</sub>
