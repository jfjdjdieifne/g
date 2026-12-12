import unittest
from unittest.mock import patch

from video_engine.adapters.ffmpeg import FFmpegAdapter


class FFmpegAdapterTests(unittest.TestCase):
    def test_concat_manifest_uses_real_newline_and_escapes_paths(self):
        line = FFmpegAdapter._concat_quote("/tmp/a folder/it's a clip.mp4")
        self.assertTrue(line.endswith("\n"))
        self.assertFalse(line.endswith("\\n"))
        self.assertIn("a folder", line)
        self.assertIn("'\\''", line)

    def test_assemble_writes_one_manifest_line_per_input(self):
        adapter = FFmpegAdapter()
        captured = {}

        def fake_run(argv, **kwargs):
            listing = argv[argv.index("-i") + 1]
            with open(listing, encoding="utf-8") as stream:
                captured["manifest"] = stream.read()
            captured["argv"] = argv
            return {"returncode": 0}

        with patch("video_engine.adapters.ffmpeg.run_tool", side_effect=fake_run):
            adapter.assemble(["/tmp/one.mp4", "/tmp/two.mp4"], "/tmp/out.mp4")

        self.assertEqual(len(captured["manifest"].splitlines()), 2)
        self.assertNotIn("\\nfile", captured["manifest"])
        self.assertIn("-f", captured["argv"])
        self.assertIn("concat", captured["argv"])

    def test_assemble_rejects_empty_inputs(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            FFmpegAdapter().assemble([], "/tmp/out.mp4")


if __name__ == "__main__":
    unittest.main()
