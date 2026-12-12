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

    def test_probe_requires_real_packaged_chromium_launch(self):
        import os
        import subprocess
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tools = root / "youtube_documentary" / "tools"
            tools.mkdir(parents=True)
            (tools / "render_webgl_profile.mjs").write_text("")
            results = [
                subprocess.CompletedProcess([], 1, "", "chromium shared library missing"),
                subprocess.CompletedProcess([], 0, "ffmpeg-path", ""),
            ]
            with patch("video_engine.adapters.webgl_profile.shutil.which", return_value="/usr/bin/node"), \
                 patch("video_engine.adapters.webgl_profile.subprocess.run", side_effect=results), \
                 patch.dict(os.environ, {"DOCENGINE_NODE_MODULES": "/tmp/node_modules", "DOCENGINE_PYTHON": "python"}):
                result = WebGLProfileAdapter(root).probe()
            self.assertFalse(result["available"])
            self.assertIn("chromium shared library missing", result["reason"])

    def test_execute_returns_workspace_relative_final_mp4_receipt(self):
        import json
        import os
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            profile = self._profile(root, "demo")
            (profile / "render.json").write_text(json.dumps({"movie_output": "final.mp4"}))
            tools = root / "youtube_documentary" / "tools"
            tools.mkdir(parents=True, exist_ok=True)
            (tools / "render_webgl_profile.mjs").write_text("")
            (tools / "mix_webgl_profile.py").write_text("")
            workspace = root / "job"

            def fake_run(argv, **kwargs):
                if argv[1].endswith("mix_webgl_profile.py"):
                    output = Path(kwargs["env"]["DOCENGINE_BUILD"]) / "final.mp4"
                    output.write_bytes(b"encoded")
                return {"returncode": 0}

            with patch("video_engine.adapters.webgl_profile.shutil.which", return_value="/usr/bin/node"), \
                 patch("video_engine.adapters.webgl_profile.run_tool", side_effect=fake_run), \
                 patch.dict(os.environ, {"DOCENGINE_NODE_MODULES": "/tmp/node_modules", "DOCENGINE_PYTHON": "python"}):
                result = WebGLProfileAdapter(root).execute({"profile": "demo"}, str(workspace))

            self.assertEqual(result["artifacts"], [{"path": "webgl/final.mp4"}])
            self.assertEqual(result["bytes"], len(b"encoded"))


    def test_repository_internet_profile_passes_style_material_and_display_gates(self):
        import json
        import sys

        repo = Path(__file__).resolve().parents[1]
        project = repo / "youtube_documentary" / "engine" / "projects" / "internet_message"
        tools = repo / "youtube_documentary" / "tools"
        sys.path.insert(0, str(tools))
        from style_contract import style_errors
        from documentary_materials import material_errors
        from production_policy import display_errors

        materials = json.loads((project / "MATERIALS.json").read_text(encoding="utf-8"))
        style = json.loads((project / "style_contract.json").read_text(encoding="utf-8"))
        display = json.loads((project / "display_manifest.json").read_text(encoding="utf-8"))
        render = json.loads((project / "render.json").read_text(encoding="utf-8"))

        self.assertEqual(style_errors(style, materials), [])
        self.assertEqual(material_errors(materials), [])
        self.assertEqual(display_errors(display), [])
        self.assertEqual(render["duration"], 10)
        self.assertEqual(render["fps"], 24)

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
