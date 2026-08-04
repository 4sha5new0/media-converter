# Third-Party Notices

## ffmpeg / ffprobe

This application bundles `ffmpeg.exe` and `ffprobe.exe` binaries (via
`download-ffmpeg.ps1`, sourced from the BtbN/FFmpeg-Builds "win64-gpl"
build: https://github.com/BtbN/FFmpeg-Builds) to perform audio and video
conversion.

- ffmpeg is licensed under the GNU General Public License (GPL) version 2
  or later, because this build includes GPL-only components (libx264,
  libx265) used for the H.264/H.265 encoding options in this app.
- ffmpeg/ffprobe are invoked as **separate external processes** via
  `subprocess` (see `src/av_converter.py`) — this application's own source
  code (MIT-licensed) is not linked with ffmpeg and is distributed
  independently of it.
- ffmpeg source code and licensing details: https://ffmpeg.org/legal.html
- Build source: https://github.com/BtbN/FFmpeg-Builds

If you redistribute a build of this app that bundles the ffmpeg/ffprobe
binaries, you are redistributing GPL-licensed software alongside it and
should keep this notice, and the ffmpeg project's own license text,
available to your users. See https://ffmpeg.org/legal.html for ffmpeg's
full license text and source availability.

## Pillow

Image conversion uses [Pillow](https://python-pillow.org/), licensed under
the open source HPND (MIT-CMU style) license. See
https://github.com/python-pillow/Pillow/blob/main/LICENSE.
