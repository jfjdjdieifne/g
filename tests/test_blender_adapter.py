import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from video_engine.adapters.blender import BlenderAdapter


class BlenderAdapterTests(unittest.TestCase):
    def test_rejects_blend_file_outside_job_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            job = root / "job"
            job.mkdir()
            outside = root / "outside.blend"
            outside.write_bytes(b"blend")
            with patch("video_engine.adapters.blender.shutil.which", return_value="/usr/bin/blender"):
                errors = BlenderAdapter().validate(
                    {"blend_file": str(outside), "output": "frames/frame_", "frame_start": 1, "frame_end": 10},
                    str(job),
                )
            self.assertTrue(any("inside the job workspace" in error for error in errors))

    def test_accepts_workspace_blend_and_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            blend = root / "scene.blend"
            blend.write_bytes(b"blend")
            with patch("video_engine.adapters.blender.shutil.which", return_value="/usr/bin/blender"):
                errors = BlenderAdapter().validate(
                    {"blend_file": "scene.blend", "output": "frames/frame_", "frame_start": 1, "frame_end": 10},
                    str(root),
                )
            self.assertEqual(errors, [])

    def test_execute_returns_workspace_relative_frame_receipts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            blend = root / "scene.blend"
            blend.write_bytes(b"blend")

            def fake_run(argv, **kwargs):
                (root / "frames").mkdir(exist_ok=True)
                (root / "frames" / "frame_0001.png").write_bytes(b"frame1")
                (root / "frames" / "frame_0002.png").write_bytes(b"frame2")
                return {"returncode": 0}

            with patch("video_engine.adapters.blender.shutil.which", return_value="/usr/bin/blender"), \
                 patch("video_engine.adapters.blender.run_tool", side_effect=fake_run):
                result = BlenderAdapter().execute(
                    {"blend_file": "scene.blend", "output": "frames/frame_", "frame_start": 1, "frame_end": 2},
                    str(root),
                )
            self.assertEqual(result["frame_count"], 2)
            self.assertEqual(result["artifacts"], [
                {"path": "frames/frame_0001.png"}, {"path": "frames/frame_0002.png"}
            ])

    def test_rejects_invalid_frame_range(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            blend = root / "scene.blend"
            blend.write_bytes(b"blend")
            with patch("video_engine.adapters.blender.shutil.which", return_value="/usr/bin/blender"):
                errors = BlenderAdapter().validate(
                    {"blend_file": "scene.blend", "output": "frames/frame_", "frame_start": 10, "frame_end": 1},
                    str(root),
                )
            self.assertIn("frame range must satisfy 1 <= frame_start <= frame_end", errors)


if __name__ == "__main__":
    unittest.main()
