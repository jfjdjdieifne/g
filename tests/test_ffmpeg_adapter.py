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

    def test_execute_confines_inputs_and_output_to_workspace_and_returns_receipt_artifact(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "input.mp4"
            source.write_bytes(b"source")
            output = root / "rendered" / "final.mp4"

            def fake_assemble(inputs, out, fps, audio_input=None):
                Path(out).write_bytes(b"encoded")

            adapter = FFmpegAdapter()
            with patch.object(adapter, "assemble", side_effect=fake_assemble):
                result = adapter.execute({"inputs": ["input.mp4"], "output": "rendered/final.mp4"}, directory)

            self.assertEqual(result["artifact"], str(output))
            self.assertEqual(result["artifacts"], [{"path": "rendered/final.mp4"}])

            with self.assertRaisesRegex(ValueError, "inside the job workspace"):
                adapter.execute({"inputs": ["/etc/passwd"], "output": "rendered/out.mp4"}, directory)

    def test_assemble_rejects_empty_inputs(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            FFmpegAdapter().assemble([], "/tmp/out.mp4")


if __name__ == "__main__":
    unittest.main()
