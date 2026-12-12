"""Render a trusted, authored .blend asset inside an isolated job workspace."""
import shutil
from pathlib import Path

from .command import run_tool
from .ffmpeg import FFmpegAdapter


class BlenderAdapter:
    name = "blender"

    def probe(self):
        executable = shutil.which("blender")
        return {
            "available": bool(executable),
            "executable": executable,
            "mode": "render-existing-blend-scene",
            "scene_authoring": False,
        }

    @staticmethod
    def _workspace_path(workspace, value, label, must_exist=False):
        root = Path(workspace).resolve()
        candidate = Path(value)
        if candidate.is_absolute():
            resolved = candidate.resolve()
        else:
            resolved = (root / candidate).resolve()
        try:
            resolved.relative_to(root)
        except ValueError:
            raise ValueError(f"{label} must stay inside the job workspace")
        if must_exist and not resolved.is_file():
            raise ValueError(f"{label} does not exist: {resolved}")
        return resolved

    def validate(self, task, workspace=None):
        errors = []
        if not task.get("blend_file"):
            errors.append("blend_file is required")
        if not task.get("output"):
            errors.append("output is required")
        if not shutil.which("blender"):
            errors.append("blender executable is unavailable")
        try:
            start = int(task.get("frame_start", 1))
            end = int(task.get("frame_end", 1))
            if start < 1 or end < start:
                errors.append("frame range must satisfy 1 <= frame_start <= frame_end")
        except (TypeError, ValueError):
            errors.append("frame_start and frame_end must be integers")
        if workspace and task.get("blend_file") and task.get("output"):
            try:
                self._workspace_path(workspace, task["blend_file"], "blend_file", must_exist=True)
                self._workspace_path(workspace, task["output"], "output")
            except ValueError as exc:
                errors.append(str(exc))
        return errors

    def execute(self, task, workspace):
        errors = self.validate(task, workspace)
        if errors:
            raise ValueError("; ".join(errors))
        executable = shutil.which("blender")
        blend = self._workspace_path(workspace, task["blend_file"], "blend_file", must_exist=True)
        output = self._workspace_path(workspace, task["output"], "output")
        output.parent.mkdir(parents=True, exist_ok=True)
        argv = [
            executable, "--background", str(blend), "--render-output", str(output),
            "--frame-start", str(int(task.get("frame_start", 1))),
            "--frame-end", str(int(task.get("frame_end", 1))), "--render-anim",
        ]
        run_tool(argv, timeout=int(task.get("timeout_seconds", 7200)), cwd=str(Path(workspace).resolve()))
        matches = sorted(p for p in output.parent.glob(output.name + "*") if p.is_file())
        if output.is_file() and output not in matches:
            matches.insert(0, output)
        if not matches:
            raise RuntimeError(f"Blender completed but no output frames/files were found for: {output}")
        root = Path(workspace).resolve()
        artifacts = [{"path": path.relative_to(root).as_posix()} for path in matches]
        return {"artifact": str(matches[0]), "artifacts": artifacts, "frame_count": len(matches)}

    def inspect(self, artifact):
        path = Path(artifact)
        if not path.is_file():
            return {"artifact": str(path), "exists": False}
        if path.suffix.lower() in {".mp4", ".mov", ".mkv"}:
            return {"artifact": str(path), "exists": True, "media": FFmpegAdapter().inspect(str(path))}
        return {"artifact": str(path), "exists": True, "kind": "rendered-file-or-frame"}
