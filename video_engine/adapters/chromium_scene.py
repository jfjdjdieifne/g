"""Adapter to the repository's existing Three.js/Chromium scene renderer.

The underlying build_scene.py CLI is positional:
    build_scene.py CONFIG [OUTPUT_NAME] [POSTER_TIME]
The probe launches Chromium; file presence alone is not runtime availability.
"""
from pathlib import Path
import math
import shutil
import subprocess

from .command import run_tool
from .adapters.ffmpeg import FFmpegAdapter


class ChromiumSceneAdapter:
    name = "chromium_scene"

    def __init__(self, project_root):
        self.project = Path(project_root).resolve()

    def probe(self):
        script = self.project / "tools" / "build_scene.py"
        python = shutil.which("python3")
        result = {
            "available": False,
            "renderer": "repository build_scene.py + Playwright Chromium",
            "entrypoint": str(script),
            "python": python,
            "cli": "CONFIG [OUTPUT_NAME] [POSTER_TIME]",
        }
        if not script.is_file():
            result["reason"] = "build_scene.py is missing"
            return result
        if not python:
            result["reason"] = "python3 is unavailable"
            return result

        smoke = (
            "import asyncio\n"
            "from playwright.async_api import async_playwright\n"
            "async def main():\n"
            "  async with async_playwright() as p:\n"
            "    browser = await p.chromium.launch(headless=True, args=['--no-sandbox'])\n"
            "    await browser.close()\n"
            "asyncio.run(main())\n"
        )
        try:
            check = subprocess.run(
                [python, "-c", smoke], capture_output=True, text=True,
                timeout=45, check=False,
            )
        except subprocess.TimeoutExpired:
            result["reason"] = "Playwright Chromium launch probe timed out"
            return result
        result["available"] = check.returncode == 0
        result["probe_returncode"] = check.returncode
        if check.returncode:
            result["reason"] = (check.stderr or check.stdout or "Chromium launch failed")[-2000:]
        return result

    def validate(self, task):
        errors = []
        scene_config = task.get("scene_config")
        if not scene_config:
            return ["scene_config is required"]
        config = (self.project / scene_config).resolve()
        try:
            config.relative_to(self.project)
        except ValueError:
            errors.append("scene_config must stay inside youtube_documentary project")
        if not config.is_file():
            errors.append(f"scene config not found: {config}")
        output_name = task.get("output_name")
        if output_name:
            output_path = Path(output_name)
            if output_path.is_absolute() or ".." in output_path.parts:
                errors.append("output_name must be a relative filename/path without '..'")
        if task.get("poster_time") is not None:
            try:
                poster_time = float(task["poster_time"])
                if not math.isfinite(poster_time) or poster_time < 0:
                    errors.append("poster_time must be a finite non-negative number")
            except (TypeError, ValueError):
                errors.append("poster_time must be a finite non-negative number")
        return errors

    def execute(self, task, workspace):
        errors = self.validate(task)
        if errors:
            raise ValueError("; ".join(errors))
        config = (self.project / task["scene_config"]).resolve()
        argv = ["python3", str(self.project / "tools" / "build_scene.py"), str(config)]
        if task.get("output_name") is not None:
            argv.append(str(task["output_name"]))
        if task.get("poster_time") is not None:
            if task.get("output_name") is None:
                argv.append("")
            argv.append(str(task["poster_time"]))
        return run_tool(argv, timeout=int(task.get("timeout_seconds", 7200)))

    def inspect(self, artifact):
        path = Path(artifact)
        if not path.is_file():
            return {"artifact": str(path), "exists": False}
        metadata = FFmpegAdapter().inspect(str(path))
        return {"artifact": str(path), "exists": True, "media": metadata}
