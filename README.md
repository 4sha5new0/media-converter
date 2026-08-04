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
- Ships as a **single portable .exe** on Windows — no installer required,
  and **ffmpeg/ffprobe are bundled inside** (no separate ffmpeg install
  needed to use the released exe).

## Requirements

- **Running the released .exe**: nothing else — ffmpeg is bundled in.
- **Running from source**: Python 3.9+, plus ffmpeg on `PATH` (only needed
  for audio/video conversion — image conversion works without it).

## Running from source

```bash
pip install -r requirements.txt
python main.py
```

## Building the Windows .exe

A GitHub Actions workflow (`.github/workflows/build.yml`) builds
`MediaConverter.exe` automatically whenever a tag like `v1.0.0` is pushed,
downloads a static ffmpeg build, bundles it into the exe, and attaches the
result to the corresponding GitHub Release — no Windows machine needed to
produce it.

To build locally on Windows instead:

```powershell
.\build.ps1
# or: build.bat
```

This runs `download-ffmpeg.ps1` (fetches `ffmpeg.exe`/`ffprobe.exe` into
`ffmpeg_bin\`, skipped if already present) and then PyInstaller, producing
`dist\MediaConverter.exe` — a single file, no installation required, with
ffmpeg bundled inside. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
for ffmpeg's license/attribution, since it's GPL-licensed.

### Antivirus false positives

Windows Defender (and some other antivirus engines) sometimes flag
PyInstaller `--onefile` executables as suspicious. This is a very common,
widely-documented false positive for this kind of packaging — it's about
*how* the exe is packed (a self-extracting archive containing a Python
runtime), not the code itself. Mitigations already applied here:

- UPX compression is disabled (`upx=False` in `media_converter.spec`) —
  UPX-packed executables are the single biggest trigger for this.
- The exe carries proper version/company metadata (`version_info.txt`)
  instead of looking anonymous.

If it's still flagged after rebuilding:
1. Submit the file at
   [Microsoft Defender's false-positive submission page](https://www.microsoft.com/en-us/wdsi/filesubmission) —
   Defender-specific flags are usually cleared within a day or two once
   reviewed.
2. For a more permanent fix (removes the "Unknown Publisher" warning too),
   sign the exe with a code-signing certificate — this costs money
   (roughly $100-400/year from a CA) and isn't set up in this project by
   default, but is the only fix that reliably prevents future false
   positives across all antivirus vendors and SmartScreen.

## Project layout

```
media-converter/
├── main.py                  # entry point
├── src/
│   ├── gui.py                # tkinter GUI
│   ├── file_signature.py     # magic-byte format detection
│   ├── image_converter.py    # Pillow-based image conversion
│   ├── av_converter.py       # ffmpeg command building/execution
│   └── i18n.py                # EN/JA string table
├── media_converter.spec      # PyInstaller spec (bundles ffmpeg_bin/ if present)
├── download-ffmpeg.ps1       # fetches ffmpeg.exe/ffprobe.exe into ffmpeg_bin/
├── build.ps1 / build.bat     # local Windows build scripts
├── THIRD_PARTY_NOTICES.md    # ffmpeg (GPL) attribution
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
- Windows版は**インストール不要の単一exeファイル**として配布され、
  **ffmpeg/ffprobeも同梱**されています（配布されたexeを使う場合、別途
  ffmpegをインストールする必要はありません）。

## 必要環境

- **配布済みexeを使う場合**: 追加インストール不要（ffmpegは同梱済み）。
- **ソースから実行する場合**: Python 3.9以上、および `PATH` 上の
  ffmpeg（音声・動画変換にのみ必要。画像変換のみであれば不要です）。

## ソースから実行する

```bash
pip install -r requirements.txt
python main.py
```

## Windows用exeのビルド

`v1.0.0` のようなタグをpushすると、GitHub Actions
（`.github/workflows/build.yml`）が自動的に静的ビルドのffmpegを取得して
`MediaConverter.exe` に同梱・ビルドし、対応するGitHub Releaseに添付します。
Windows環境を用意しなくてもexeを生成できます。

ローカルのWindows環境でビルドする場合:

```powershell
.\build.ps1
# または: build.bat
```

`download-ffmpeg.ps1` が `ffmpeg.exe`/`ffprobe.exe` を `ffmpeg_bin\` に
取得し（既にあればスキップ）、続けてPyInstallerが実行され、ffmpeg同梱の
`dist\MediaConverter.exe` が生成されます。ffmpegはGPLライセンスのため、
帰属表示については [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を
参照してください。

### ウイルスチェックの誤検知について

PyInstallerの `--onefile` 形式のexeは、Windows Defenderなど一部のアンチ
ウイルスソフトに誤検知されることがあります。これはこの形式のパッケージング
（Pythonランタイムを含む自己展開型アーカイブ）でよく知られた誤検知であり、
コードの内容自体が問題なのではありません。本プロジェクトでは以下の対策を
すでに反映済みです:

- UPX圧縮を無効化（`media_converter.spec` の `upx=False`）— 誤検知の
  最大要因のひとつです。
- exeにバージョン情報・会社名などのメタデータを埋め込み（`version_info.txt`）、
  「素性不明のファイル」に見えないようにしています。

再ビルドしても引っかかる場合:
1. [Microsoft Defenderの誤検知報告ページ](https://www.microsoft.com/en-us/wdsi/filesubmission)
   にファイルを提出してください。Defenderに関しては、審査後1〜2日程度で
   解除されることが多いです。
2. より恒久的に解決したい場合は、コード署名証明書でexeに署名する方法が
   あります（「発行元不明」の警告も消えます）。年間おおよそ1〜4万円程度の
   費用がかかり、本プロジェクトにはデフォルトでは組み込まれていませんが、
   すべてのアンチウイルス・SmartScreenに対して確実に効く唯一の恒久対策です。

## ライセンス

MIT — [LICENSE](LICENSE) を参照してください。
