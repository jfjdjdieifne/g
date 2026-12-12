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
