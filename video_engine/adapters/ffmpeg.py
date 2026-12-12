"""FFmpeg/ffprobe adapter for deterministic assembly and media inspection."""
import json
import math
import os
import shutil
import tempfile
from pathlib import Path

from .command import run_tool


class FFmpegAdapter:
    name = "ffmpeg"

    def probe(self):
        ffmpeg = shutil.which("ffmpeg")
        ffprobe = shutil.which("ffprobe")
        return {"available": bool(ffmpeg and ffprobe), "ffmpeg": ffmpeg, "ffprobe": ffprobe}

    def validate(self, task):
        errors = []
        for key in ("inputs", "output"):
            if not task.get(key):
                errors.append(f"{key} is required")
        inputs = task.get("inputs")
        if inputs is not None and (not isinstance(inputs, list) or not inputs):
            errors.append("inputs must be a non-empty list")
        try:
            fps = float(task.get("fps", 24))
            if not math.isfinite(fps) or fps <= 0:
                errors.append("fps must be a finite positive number")
        except (TypeError, ValueError):
            errors.append("fps must be a finite positive number")
        return errors

    @staticmethod
    def _concat_quote(path):
        # FFmpeg concat demuxer uses its own single-quote/backslash syntax,
        # not shell quoting. Keep this independent of shell=True.
        absolute = os.path.abspath(os.fspath(path))
        escaped = absolute.replace("\\", "\\\\").replace("'", "'\\''")
        return "file '" + escaped + "'\n"

    def assemble(self, inputs, output, fps=24, audio_input=None):
        if not inputs:
            raise ValueError("at least one rendered segment is required")
        fd, listing = tempfile.mkstemp(prefix="ve-concat-", suffix=".txt", text=True)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
                for path in inputs:
                    stream.write(self._concat_quote(path))
            argv = ["ffmpeg", "-hide_banner", "-y", "-f", "concat", "-safe", "0", "-i", listing]
            if audio_input:
                argv += [
                    "-i", audio_input, "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-shortest",
                ]
            else:
                argv += ["-map", "0:v:0", "-map", "0:a?", "-c", "copy"]
            argv += ["-movflags", "+faststart", output]
            return run_tool(argv)
        finally:
            os.unlink(listing)

    @staticmethod
    def _inside(root, value, label, must_exist=False):
        candidate = Path(value)
        resolved = candidate.resolve() if candidate.is_absolute() else (root / candidate).resolve()
        try:
            resolved.relative_to(root)
        except ValueError as exc:
            raise ValueError(f"{label} must stay inside the job workspace") from exc
        if must_exist and not resolved.is_file():
            raise ValueError(f"{label} does not exist: {resolved}")
        return resolved

    def inspect(self, artifact):
        raw = run_tool([
            "ffprobe", "-v", "error", "-show_streams", "-show_format",
            "-of", "json", artifact,
        ])
        return json.loads(raw["stdout"])

    def execute(self, task, workspace):
        errors = self.validate(task)
        if errors:
            raise ValueError("; ".join(errors))
        root = Path(workspace).resolve()
        root.mkdir(parents=True, exist_ok=True)
        inputs = [self._inside(root, p, "input", must_exist=True) for p in task["inputs"]]
        output = self._inside(root, task["output"], "output")
        output.parent.mkdir(parents=True, exist_ok=True)
        audio = task.get("audio_input")
        if audio:
            audio = self._inside(root, audio, "audio_input", must_exist=True)
        self.assemble(inputs, output, task.get("fps", 24), audio)
        if not output.is_file():
            raise RuntimeError(f"FFmpeg completed but output is missing: {output}")
        relative = output.relative_to(root).as_posix()
        return {"artifact": str(output), "artifacts": [{"path": relative}], "bytes": output.stat().st_size}
