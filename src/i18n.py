"""
Minimal i18n helper: EN / JA string table for the GUI.
Usage:
    from i18n import T
    T.lang = "ja"
    label = T("add_files")
"""

_STRINGS = {
    "app_title": {
        "en": "Media Format Converter",
        "ja": "メディアフォーマット変換ツール",
    },
    "menu_language": {"en": "Language", "ja": "言語"},
    "add_files": {"en": "Add Files...", "ja": "ファイルを追加..."},
    "remove_selected": {"en": "Remove Selected", "ja": "選択を削除"},
    "clear_all": {"en": "Clear All", "ja": "すべてクリア"},
    "output_folder": {"en": "Output folder:", "ja": "出力先フォルダ:"},
    "browse": {"en": "Browse...", "ja": "参照..."},
    "col_file": {"en": "File", "ja": "ファイル"},
    "col_ext": {"en": "Extension", "ja": "拡張子"},
    "col_category": {"en": "Category", "ja": "種類"},
    "col_detected": {"en": "Detected Format", "ja": "実際の形式"},
    "col_status": {"en": "Status", "ja": "状態"},
    "status_ok": {"en": "OK", "ja": "OK"},
    "status_mismatch": {"en": "⚠ Mismatch", "ja": "⚠ 不一致"},
    "status_unknown": {"en": "? Unknown", "ja": "? 不明"},
    "tab_image": {"en": "Image", "ja": "画像"},
    "tab_audio": {"en": "Audio", "ja": "音声"},
    "tab_video": {"en": "Video", "ja": "動画"},
    "target_format": {"en": "Target format:", "ja": "変換先フォーマット:"},
    "quality": {"en": "Quality (1-100):", "ja": "品質 (1-100):"},
    "png_level": {"en": "PNG compression level (0-9):", "ja": "PNG圧縮レベル (0-9):"},
    "webp_lossless": {"en": "Lossless WebP", "ja": "WebPを可逆圧縮にする"},
    "bitrate": {"en": "Bitrate (kbps):", "ja": "ビットレート (kbps):"},
    "flac_level": {"en": "FLAC compression level (0-8):", "ja": "FLAC圧縮レベル (0-8):"},
    "container": {"en": "Container:", "ja": "コンテナ:"},
    "video_codec": {"en": "Video codec:", "ja": "映像コーデック:"},
    "crf": {"en": "Quality / CRF (0=lossless, 51=worst):", "ja": "画質 / CRF (0=可逆, 51=最低):"},
    "preset": {"en": "Encoding preset:", "ja": "エンコード速度プリセット:"},
    "audio_codec": {"en": "Audio codec:", "ja": "音声コーデック:"},
    "audio_bitrate": {"en": "Audio bitrate (kbps):", "ja": "音声ビットレート (kbps):"},
    "convert_all": {"en": "Convert All", "ja": "すべて変換"},
    "log_title": {"en": "Log", "ja": "ログ"},
    "ready": {"en": "Ready.", "ja": "準備完了"},
    "no_files": {"en": "No files added.", "ja": "ファイルが追加されていません。"},
    "ffmpeg_missing_title": {"en": "ffmpeg not found", "ja": "ffmpeg が見つかりません"},
    "ffmpeg_missing_body": {
        "en": "ffmpeg/ffprobe was not found on PATH. Audio and video conversion "
              "will not work until ffmpeg is installed and available on PATH. "
              "Image conversion is not affected.",
        "ja": "ffmpeg/ffprobe が PATH 上に見つかりませんでした。ffmpeg をインストールし"
              "PATHに追加するまで、音声・動画の変換は動作しません。画像の変換には影響ありません。",
    },
    "mismatch_warning_title": {"en": "Extension mismatch detected", "ja": "拡張子の不一致を検出"},
    "mismatch_warning_body": {
        "en": "One or more selected files have a file extension that does not match "
              "their actual (detected) file format. See the 'Status' column for details. "
              "The actual content format will be used for conversion, not the extension.",
        "ja": "選択したファイルの中に、拡張子と実際の（検出された）フォーマットが一致しない"
              "ものがあります。詳細は「状態」列を確認してください。変換には拡張子ではなく"
              "実際の中身のフォーマットが使用されます。",
    },
    "confirm_title": {"en": "Confirm conversion", "ja": "変換の確認"},
    "confirm_lossy": {
        "en": "- {fmt}: LOSSY compression selected. Data/quality will be "
              "irreversibly reduced.",
        "ja": "- {fmt}: 非可逆圧縮（lossy）が選択されています。データ・画質は"
              "不可逆的に劣化します。",
    },
    "confirm_lossless": {
        "en": "- {fmt}: Lossless compression selected. No quality is lost, but "
              "output files may be significantly larger.",
        "ja": "- {fmt}: 可逆圧縮（lossless）が選択されています。画質は劣化しませんが、"
              "出力ファイルサイズが大きくなる場合があります。",
    },
    "confirm_proceed": {"en": "Proceed with conversion?", "ja": "変換を実行しますか?"},
    "done": {"en": "Done.", "ja": "完了しました。"},
    "converting": {"en": "Converting: {name}", "ja": "変換中: {name}"},
    "skip_unknown": {
        "en": "Skipped (unrecognized format): {name}",
        "ja": "スキップ（未対応の形式）: {name}",
    },
    "error_on_file": {"en": "Error converting {name}: {error}", "ja": "{name} の変換エラー: {error}"},
    "select_output_folder": {"en": "Select output folder", "ja": "出力先フォルダを選択"},
}


class _Translator:
    def __init__(self):
        self.lang = "en"

    def __call__(self, key: str, **kwargs) -> str:
        entry = _STRINGS.get(key)
        if entry is None:
            return key
        text = entry.get(self.lang, entry.get("en", key))
        if kwargs:
            text = text.format(**kwargs)
        return text


T = _Translator()
