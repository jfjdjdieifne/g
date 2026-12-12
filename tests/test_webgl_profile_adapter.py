import tempfile
import unittest
from pathlib import Path

from video_engine.adapters.webgl_profile import WebGLProfileAdapter


class WebGLProfileAdapterTests(unittest.TestCase):
    def _profile(self, root, slug="sample"):
        profile = root / "youtube_documentary" / "engine" / "projects" / slug
        profile.mkdir(parents=True)
        for name in ("render.json", "scene.mjs", "MATERIALS.json", "style_contract.json", "display_manifest.json"):
            (profile / name).write_text("{}")
        return profile

    def test_accepts_complete_profile_inside_projects(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self._profile(root)
            errors = WebGLProfileAdapter(root).validate({"profile": "sample", "workspace": str(root / "job")})
            self.assertEqual(errors, [])

    def test_rejects_profile_path_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            adapter = WebGLProfileAdapter(root)
            errors = adapter.validate({"profile": "../../outside", "workspace": str(root / "job")})
            self.assertTrue(any("inside" in error for error in errors))

    def test_requires_material_and_style_gates(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            profile = root / "youtube_documentary" / "engine" / "projects" / "incomplete"
            profile.mkdir(parents=True)
            (profile / "render.json").write_text("{}")
            errors = WebGLProfileAdapter(root).validate({"profile": "incomplete", "workspace": str(root / "job")})
            self.assertIn("profile missing required file: MATERIALS.json", errors)
            self.assertIn("profile missing required file: style_contract.json", errors)


if __name__ == "__main__":
    unittest.main()
