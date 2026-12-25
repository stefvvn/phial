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

- **Phial rebrand & Astral theme**: new default Astral theme, magical energy texture, faceted crystal app & Stream Deck icons, and Astral Starlight Chime sounds, with a live toggle back to the classic Vial style in Settings
- **Copy for Discord**: one-click size-targeted GPU H.264/AAC export (`10 MB` / `50 MB` / `100 MB` limit, lossless fast-path when small enough) straight to the clipboard for `Ctrl+V`
- **Player review controls**: playback speed (`0.25×` / `0.5×` / `1×` / `2×`), frame-stepping (`,` / `.`), and trim-range loop toggle (`l`)
- **Auto clips**: automatic clips for kills, objectives, laughter, and excitement, detected locally
- **League of Legends**: timeline marks for kills and objectives, plus match summaries (champion, KDA, result)
- **World of Warcraft**: timeline marks, named boss/event signs, encounter & Mythic+ summary cards, auto clips from `/combatlog` (all WoW flavors), and a quiet `/combatlog` reminder in Settings
- **Audio waveform on the timeline**: dual-channel Game + Voice/Mic peak waveform inside the trim bar (captured zero-overhead in `moov/udta/wave`, with background decoding for older clips)
- **Automatic game recording**: record every game on its own with a disk-aware space cap (`Auto` mode, protected free-space floor, and Settings headroom meter)
- **Separate audio tracks & mic volume**: keep game and microphone on separate tracks, with adjustable mic volume
- **Search, stars, and renaming** in the clip library
- **YouTube uploads**: direct uploads using your own Google OAuth Desktop key
- **Fork builds & updates**: standalone installer (`Phial-Setup.exe`, unsigned) and updates from this repository
