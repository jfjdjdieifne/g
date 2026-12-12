"""Adapter for the repository's original shared Three.js/WebGL film renderer."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from .command import run_tool
from .ffmpeg import FFmpegAdapter


class WebGLProfileAdapter:
    name = "webgl_profile"

    def __init__(self, repo_root):
        self.repo = Path(repo_root).resolve()
        self.tools = self.repo / "youtube_documentary" / "tools"
        self.engine = self.repo / "youtube_documentary" / "engine"

    def _environment(self):
        env = os.environ.copy()
        env.setdefault("DOCENGINE_NODE_MODULES", str(self.engine / "node_modules"))
        env.setdefault("DOCENGINE_PYTHON", shutil.which("python3") or "python3")
        return env

    def probe(self):
        node = shutil.which("node")
        env = self._environment()
        deps = Path(env["DOCENGINE_NODE_MODULES"])
        python = env["DOCENGINE_PYTHON"]
        result = {
            "available": False,
            "renderer": "shared Three.js + Puppeteer + packaged Chromium + FFmpeg mix",
            "node": node,
            "python": python,
            "node_modules": str(deps),
        }
        if not node:
            result["reason"] = "node is unavailable"
            return result
        if not (self.tools / "render_webgl_profile.mjs").is_file():
            result["reason"] = "shared WebGL renderer entrypoint is missing"
            return result
        node_check = (
            "import path from 'node:path';"
            "import {pathToFileURL} from 'node:url';"
            "const d=process.env.DOCENGINE_NODE_MODULES;"
            "for (const p of ['puppeteer-core/lib/esm/puppeteer/puppeteer-core.js',"
            "'@sparticuz/chromium/build/esm/index.js',"
            "'@sparticuz/chromium/build/esm/lambdafs.js','three/build/three.module.js']) "
            "await import(pathToFileURL(path.join(d,p)));"
            "console.log('webgl modules import successfully');"
        )
        try:
            n = subprocess.run(
                [node, "--input-type=module", "-e", node_check],
                capture_output=True, text=True, timeout=30, env=env, check=False,
            )
            p = subprocess.run(
                [python, "-c", "import numpy, PIL, imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"],
                capture_output=True, text=True, timeout=30, env=env, check=False,
            )
        except subprocess.TimeoutExpired:
            result["reason"] = "WebGL dependency probe timed out"
            return result
        result["node_probe_returncode"] = n.returncode
        result["python_probe_returncode"] = p.returncode
        result["available"] = n.returncode == 0 and p.returncode == 0
        if not result["available"]:
            result["reason"] = (n.stderr + "\n" + p.stderr)[-3000:]
        else:
            result["ffmpeg"] = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
        return result

    def validate(self, task):
        errors = []
        slug = task.get("profile")
        if not isinstance(slug, str) or not slug.strip():
            return ["profile slug is required"]
        profile = (self.engine / "projects" / slug).resolve()
        try:
            profile.relative_to((self.engine / "projects").resolve())
        except ValueError:
            return ["profile must stay inside youtube_documentary/engine/projects"]
        for name in ("render.json", "scene.mjs", "MATERIALS.json", "style_contract.json", "display_manifest.json"):
            if not (profile / name).is_file():
                errors.append(f"profile missing required file: {name}")
        if not task.get("workspace"):
            errors.append("workspace is required")
        return errors

    def execute(self, task, workspace):
        payload = dict(task)
        payload["workspace"] = workspace
        errors = self.validate(payload)
        if errors:
            raise ValueError("; ".join(errors))
        profile = (self.engine / "projects" / task["profile"]).resolve()
        work = Path(workspace).resolve() / "webgl"
        work.mkdir(parents=True, exist_ok=True)
        env = self._environment()
        env["DOCENGINE_BUILD"] = str(work)
        timeout = int(task.get("timeout_seconds", 14400))
        run_tool(
            [shutil.which("node") or "node", str(self.tools / "render_webgl_profile.mjs"), str(profile)],
            timeout=timeout, env=env, cwd=str(self.repo),
        )
        run_tool(
            [env["DOCENGINE_PYTHON"], str(self.tools / "mix_webgl_profile.py"), str(profile)],
            timeout=timeout, env=env, cwd=str(self.repo),
        )
        config = json.loads((profile / "render.json").read_text(encoding="utf-8"))
        artifact = work / config["movie_output"]
        if not artifact.is_file():
            raise RuntimeError(f"WebGL renderer completed but final mux is missing: {artifact}")
        relative = artifact.relative_to(Path(workspace).resolve()).as_posix()
        return {
            "artifact": str(artifact),
            "profile": task["profile"],
            "artifacts": [{"path": relative}],
            "bytes": artifact.stat().st_size,
        }

    def inspect(self, artifact):
        path = Path(artifact)
        if not path.is_file():
            return {"artifact": str(path), "exists": False}
        return {"artifact": str(path), "exists": True, "media": FFmpegAdapter().inspect(str(path))}
