<p align="center">
  <img src="site/public/og.jpg" alt="Vial: a grimy vial of blood standing on a bloody floor" width="100%">
</p>

<br>

<p align="center">
  Clip and record your games on Windows. Small, native, written in <a href="https://blood-lang.org">Blood</a>.
</p>

<br>

<p align="center">
  <a href="https://github.com/stefvvn/vial/releases/latest/download/Vial-Setup.exe">
    <img src="assets/download.svg" alt="Download for Windows" height="54">
  </a>
</p>

<br>

This is a fork of [Vial](https://github.com/bentsignal/vial). The installer is unsigned for now, so Windows SmartScreen
will warn when you run it. It adds:

- **Auto clips** of kills, objectives, laughter and yelling, found on your own computer
- **League of Legends**: kills and objectives on the timeline, and how the match went
- **World of Warcraft**: boss kills, wipes, Mythic+, Arena, deaths and PvP kills on the timeline (from `/combatlog`)
- **Every game recorded** on its own, within the room you give it
- **Game and microphone apart** in clips and recordings, and a volume for the microphone
- **Search, stars and names** for clips
- **Upload to YouTube**

## What that costs

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/fork-dark.svg">
  <img src="assets/fork-light.svg" alt="This fork beside the original Vial: more code and somewhat larger programs, but the same memory and processor use while recording" width="100%">
</picture>

<sub>Memory and processor: recording the desktop at 1080p60 with a buffer of 15 seconds, no game running. Runs of the same
program differed more than the two programs did. Listening for reactions only happens in a game, and takes about
2% of one core more.</sub>

## Uploading to YouTube

Vial uploads with a key of your own from Google, which is free:

1. At [console.cloud.google.com/auth/overview/personal](https://console.cloud.google.com/auth/overview/personal),
   create a project and a client of the kind "Desktop app", and download its JSON file.
2. Enable "YouTube Data API v3" for that project.
3. In Vial, open Settings, YouTube, press "Choose key file" and pick that file.

Vial can only upload. It cannot see or change your other videos.
