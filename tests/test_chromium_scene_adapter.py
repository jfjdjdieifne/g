import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import subprocess

from video_engine.adapters.chromium_scene import ChromiumSceneAdapter


class ChromiumSceneAdapterTests(unittest.TestCase):
    def test_execute_uses_existing_positional_cli_and_isolated_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "project"
            workspace = Path(directory) / "job"
            (root / "tools").mkdir(parents=True)
            (root / "tools" / "build_scene.py").write_text("# existing renderer")
            (root / "scenes").mkdir()
            (root / "scenes" / "shot.json").write_text("{}")
            adapter = ChromiumSceneAdapter(root)

            def fake_run(argv, **kwargs):
                output = Path(kwargs["env"]["VIDEO_ENGINE_OUTPUT_DIR"]) / "shot_test.mp4"
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_bytes(b"fake-encoded-mp4")
                return {"returncode": 0, "argv": argv}

            with patch("video_engine.adapters.chromium_scene.run_tool", side_effect=fake_run) as run:
                result = adapter.execute({
                    "scene_config": "scenes/shot.json",
                    "output_name": "shot_test.mp4",
                    "poster_time": 2.5,
                }, str(workspace))

            argv = run.call_args.args[0]
            kwargs = run.call_args.kwargs
            self.assertEqual(argv[0:2], ["python3", str(root / "tools" / "build_scene.py")])
            self.assertEqual(argv[2], str(root / "scenes" / "shot.json"))
            self.assertEqual(argv[3:], ["shot_test.mp4", "2.5"])
            self.assertNotIn("--output", argv)
            self.assertEqual(kwargs["cwd"], str(root))
            self.assertEqual(kwargs["env"]["VIDEO_ENGINE_WORKSPACE"], str(workspace.resolve()))
            self.assertEqual(result["artifact"], str(workspace / "renders" / "shot_test.mp4"))
            self.assertEqual(result["artifact_bytes"], len(b"fake-encoded-mp4"))
            self.assertEqual(result["artifacts"], [{"path": "renders/shot_test.mp4"}])

    def test_rejects_config_path_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            adapter = ChromiumSceneAdapter(root)
            self.assertTrue(any("inside" in error for error in adapter.validate({"scene_config": "../outside.json"})))

    def test_requires_scene_config(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(ChromiumSceneAdapter(directory).validate({}), ["scene_config is required"])

    def test_probe_does_not_claim_available_when_browser_launch_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            (root / "tools" / "build_scene.py").write_text("# renderer")
            with patch("video_engine.adapters.chromium_scene.shutil.which", return_value="/usr/bin/python3"), \
                 patch("video_engine.adapters.chromium_scene.subprocess.run",
                       return_value=subprocess.CompletedProcess([], 1, "", "browser missing")):
                result = ChromiumSceneAdapter(root).probe()
            self.assertFalse(result["available"])
            self.assertIn("browser missing", result["reason"])

    def test_execute_requires_job_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "tools").mkdir()
            (root / "tools" / "build_scene.py").write_text("# existing renderer")
            (root / "scenes").mkdir()
            (root / "scenes" / "shot.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "workspace is required"):
                ChromiumSceneAdapter(root).execute({"scene_config": "scenes/shot.json"}, "")


if __name__ == "__main__":
    unittest.main()
