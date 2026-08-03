# Media Format Converter

A free, open-source (MIT) desktop tool for converting image, audio, and
video files between formats — with a GUI in **English / 日本語**.

![Python](https://img.shields.io/badge/python-3.9%2B-blue) ![License](https://img.shields.io/badge/license-MIT-green)

## Features

- **Image conversion** (via [Pillow](https://python-pillow.org/)): JPEG, PNG,
  BMP, GIF, TIFF, WEBP, ICO. Adjustable JPEG/WEBP quality, PNG compression
  level, and a lossless-WEBP toggle.
- **Audio conversion** (via [ffmpeg](https://ffmpeg.org/)): MP3, AAC, M4A,
  OGG, Opus, FLAC, WAV, AIFF. Selectable bitrate or FLAC compression level.
- **Video conversion** (via ffmpeg): choice of container (MP4/MKV/WEBM/MOV/AVI),
  video codec (H.264/H.265/VP9/AV1/stream-copy), CRF quality, encoding
  preset, and audio codec/bitrate.
- **Extension-mismatch detection**: every file's real format is checked by
  inspecting its binary header (magic bytes), independent of its file name.
  If a file's extension doesn't match its actual content (e.g. a `.jpg` file
  that's actually a PNG), it's flagged with a warning in the file list.
- **Lossless vs. lossy notice**: before converting, you get a summary of
  which selected output formats are lossless (larger files, no quality
  loss) and which are lossy (smaller files, irreversible quality loss).
- **Multi-file selection** with a mixed batch (images + audio + video in one
  batch; each file is routed to the matching settings tab).
- **English / Japanese** UI, switchable at runtime.
- Ships as a **single portable .exe** on Windows — no installer required.

## Requirements

- Python 3.9+
- [ffmpeg](https://ffmpeg.org/download.html) on `PATH` (required only for
  audio/video conversion — image conversion works without it)

## Running from source

```bash
pip install -r requirements.txt
python main.py
```

## Building the Windows .exe

A GitHub Actions workflow (`.github/workflows/build.yml`) builds
`MediaConverter.exe` automatically whenever a tag like `v1.0.0` is pushed,
and attaches it to the corresponding GitHub Release — no Windows machine
needed to produce it.

To build locally on Windows instead:

```powershell
.\build.ps1
# or: build.bat
```

This produces `dist\MediaConverter.exe` — a single file, no installation
required. Note that ffmpeg is **not bundled**; place `ffmpeg.exe` /
`ffprobe.exe` on `PATH` or next to the exe for audio/video conversion.

## Project layout

```
media-converter/
├── main.py                 # entry point
├── src/
│   ├── gui.py               # tkinter GUI
│   ├── file_signature.py    # magic-byte format detection
│   ├── image_converter.py   # Pillow-based image conversion
│   ├── av_converter.py      # ffmpeg command building/execution
│   └── i18n.py              # EN/JA string table
├── media_converter.spec     # PyInstaller spec
├── build.ps1 / build.bat    # local Windows build scripts
└── .github/workflows/build.yml
```

## License

MIT — see [LICENSE](LICENSE).

---

# メディアフォーマット変換ツール（日本語）

画像・音声・動画のファイルフォーマットを変換する、無料・オープンソース
（MITライセンス）のデスクトップツールです。GUIは **English / 日本語** に
対応しています。

## 主な機能

- **画像変換**（[Pillow](https://python-pillow.org/) 使用）: JPEG, PNG,
  BMP, GIF, TIFF, WEBP, ICO に対応。JPEG/WEBPの品質、PNGの圧縮レベル、
  WEBPの可逆圧縮（ロスレス）切り替えが可能。
- **音声変換**（[ffmpeg](https://ffmpeg.org/) 使用）: MP3, AAC, M4A, OGG,
  Opus, FLAC, WAV, AIFF に対応。ビットレートまたはFLAC圧縮レベルを選択可能。
- **動画変換**（ffmpeg使用）: コンテナ（MP4/MKV/WEBM/MOV/AVI）、映像コーデック
  （H.264/H.265/VP9/AV1/ストリームコピー）、CRF画質、エンコード速度プリセット、
  音声コーデック・ビットレートを設定可能。
- **拡張子とフォーマットの不一致検出**: ファイル名ではなく、バイナリヘッダー
  （マジックバイト）を調べて実際のフォーマットを判定します。拡張子が実際の
  中身と一致しない場合（例: 中身はPNGなのに `.jpg` になっているファイル）、
  ファイル一覧に警告として表示されます。
- **可逆圧縮／非可逆圧縮の通知**: 変換前に、選択した出力フォーマットが
  可逆圧縮（画質は劣化しないがファイルサイズは大きくなる場合がある）か、
  非可逆圧縮（画質・データが不可逆的に劣化する）かをまとめて表示します。
- **複数ファイル選択**に対応（画像・音声・動画を一括で選択した場合も、
  各ファイルは種類ごとの設定タブに自動で振り分けられます）。
- **日本語／英語**のUIを実行中に切り替え可能。
- Windows版は**インストール不要の単一exeファイル**として配布されます。

## 必要環境

- Python 3.9以上
- `PATH` 上の [ffmpeg](https://ffmpeg.org/download.html)（音声・動画変換に
  必要。画像変換のみであれば不要です）

## ソースから実行する

```bash
pip install -r requirements.txt
python main.py
```

## Windows用exeのビルド

`v1.0.0` のようなタグをpushすると、GitHub Actions
（`.github/workflows/build.yml`）が自動的に `MediaConverter.exe` を
ビルドし、対応するGitHub Releaseに添付します。Windows環境を用意しなくても
exeを生成できます。

ローカルのWindows環境でビルドする場合:

```powershell
.\build.ps1
# または: build.bat
```

`dist\MediaConverter.exe` が生成されます。単一ファイルで、インストール
作業は不要です。なお、ffmpegは同梱されていないため、音声・動画変換を
行うには `ffmpeg.exe` / `ffprobe.exe` を `PATH` に通すか、exeと同じ
フォルダに配置してください。

## ライセンス

MIT — [LICENSE](LICENSE) を参照してください。
