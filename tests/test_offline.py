"""Offline unit tests. No TV, ADB device, or network required."""

from __future__ import annotations

import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tv_remote import cli, keys  # noqa: E402


FAKE_YT_INITIAL_DATA = {
    "contents": [
        {
            "videoRenderer": {
                "videoId": "abcdefghijk",
                "title": {"simpleText": "First video"},
            }
        },
        {
            "videoRenderer": {
                "videoId": "bad-id",
                "title": {"simpleText": "Invalid id"},
            }
        },
        {
            "videoRenderer": {
                "videoId": "lmnopqrstuv",
                "title": {"runs": [{"text": "Second "}, {"text": "video"}]},
            }
        },
        {
            "videoRenderer": {
                "videoId": "shortsvid01",
                "title": {"simpleText": "A Short"},
                "thumbnailOverlays": [{"shorts": True}],
            }
        },
    ]
}


class VideoIdAllowlistTests(unittest.TestCase):
    def test_accepts_standard_youtube_ids(self) -> None:
        self.assertIsNotNone(keys.VIDEO_ID_RE.fullmatch("dQw4w9WgXcQ"))
        self.assertIsNotNone(keys.VIDEO_ID_RE.fullmatch("abcdefghijk"))
        self.assertIsNotNone(keys.VIDEO_ID_RE.fullmatch("AbC_12-xyZ9"))

    def test_rejects_invalid_ids(self) -> None:
        for video_id in ("", "short", "too-long-id!", "abcdefghij!", "abc defghij"):
            with self.subTest(video_id=video_id):
                self.assertIsNone(keys.VIDEO_ID_RE.fullmatch(video_id))

    def test_open_youtube_video_rejects_invalid_id(self) -> None:
        with self.assertRaises(ValueError):
            keys.open_youtube_video("not-a-valid-id")
        with self.assertRaises(ValueError):
            keys.open_youtube_video("abcdefghij!")


class YoutubeRendererParsingTests(unittest.TestCase):
    def test_parses_fake_yt_initial_data(self) -> None:
        results = keys._results_from_yt_initial_data(FAKE_YT_INITIAL_DATA)
        self.assertEqual(
            results,
            [("abcdefghijk", "First video"), ("lmnopqrstuv", "Second video")],
        )

    def test_skips_invalid_video_ids_when_iterating(self) -> None:
        ids = [
            renderer.get("videoId")
            for renderer in keys._iter_video_renderers(FAKE_YT_INITIAL_DATA)
        ]
        self.assertEqual(ids, ["abcdefghijk", "lmnopqrstuv", "shortsvid01"])
        self.assertNotIn("bad-id", ids)


class CliInvalidOptionTests(unittest.TestCase):
    def test_unknown_input_message(self) -> None:
        stdout = io.StringIO()
        with (
            patch.object(sys, "argv", ["tv_remote.cli"]),
            patch("tv_remote.cli._connect"),
            patch("builtins.input", side_effect=["nope", "q"]),
            patch("sys.stdout", stdout),
        ):
            cli.main()
        self.assertIn("Enter 1-19 or q.", stdout.getvalue())


class ConfigExampleTests(unittest.TestCase):
    def test_host_placeholder(self) -> None:
        example = ROOT / "config" / "tv.json.example"
        data = json.loads(example.read_text(encoding="utf-8"))
        self.assertEqual(data["host"], "YOUR_TV_IP")
        self.assertEqual(data["port"], 5555)


if __name__ == "__main__":
    unittest.main()
