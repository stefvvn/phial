<p align="center">
  <img src="site/public/og.jpg" alt="Vial: a grimy vial of blood standing on a bloody floor" width="100%">
</p>

<br>

<p align="center">
  Clip and record your games on Windows. Small, native, written in <a href="https://blood-lang.org">Blood</a>.
</p>

<br>

<p align="center">
  <a href="https://github.com/bentsignal/vial/releases/latest/download/Vial-Setup.exe">
    <img src="assets/download.svg" alt="Download for Windows" height="54">
  </a>
</p>

<br>

- Upload a clip to YouTube from Vial, as unlisted, private or public.

## Uploading to YouTube

Vial uploads with a key of your own from Google, which is free:

1. At [console.cloud.google.com/auth/overview/personal](https://console.cloud.google.com/auth/overview/personal),
   create a project and a client of the kind "Desktop app", and download its JSON file.
2. Enable "YouTube Data API v3" for that project.
3. In Vial, open Settings, YouTube, press "Choose key file" and pick that file.

Vial can only upload. It cannot see or change your other videos.
