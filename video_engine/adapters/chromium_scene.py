"""Adapter to the repository's existing Three.js/Chromium scene renderer.

The underlying build_scene.py CLI is positional:
    build_scene.py CONFIG [OUTPUT_NAME] [POSTER_TIME]
The probe launches Chromium; file presence alone is not runtime availability.
"""
from pathlib import Path
import math
import os
import shutil
import subprocess

from .command import run_tool
from .ffmpeg import FFmpegAdapter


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
        if not workspace:
            raise ValueError("workspace is required for isolated scene rendering")

        job_root = Path(workspace).resolve()
        job_root.mkdir(parents=True, exist_ok=True)
        render_root = job_root / "renders"
        render_root.mkdir(parents=True, exist_ok=True)
        config = (self.project / task["scene_config"]).resolve()
        output_name = task.get("output_name") or f"{config.stem}.mp4"
        output_path = (render_root / output_name).resolve()
        try:
            output_path.relative_to(render_root)
        except ValueError as exc:
            raise ValueError("output_name must stay inside the job render directory") from exc
        output_path.parent.mkdir(parents=True, exist_ok=True)

        argv = [
            "python3", str(self.project / "tools" / "build_scene.py"),
            str(config), output_name,
        ]
        if task.get("poster_time") is not None:
            argv.append(str(task["poster_time"]))
        env = os.environ.copy()
        env["VIDEO_ENGINE_WORKSPACE"] = str(job_root)
        env["VIDEO_ENGINE_OUTPUT_DIR"] = str(render_root)
        result = run_tool(
            argv,
            timeout=int(task.get("timeout_seconds", 7200)),
            env=env,
            cwd=str(self.project),
        )
        if not output_path.is_file():
            raise RuntimeError(f"renderer exited successfully but output is missing: {output_path}")
        result["artifact"] = str(output_path)
        result["artifact_bytes"] = output_path.stat().st_size
        result["artifacts"] = [{"path": output_path.relative_to(job_root).as_posix()}]
        return result

    def inspect(self, artifact):
        path = Path(artifact)
        if not path.is_file():
            return {"artifact": str(path), "exists": False}
        metadata = FFmpegAdapter().inspect(str(path))
        return {"artifact": str(path), "exists": True, "media": metadata}
