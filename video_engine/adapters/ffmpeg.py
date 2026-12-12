"""FFmpeg/ffprobe adapter for deterministic assembly and media inspection."""
import json
import os
import shutil
import tempfile

from .command import run_tool


class FFmpegAdapter:
    name = "ffmpeg"

    def probe(self):
        ffmpeg = shutil.which("ffmpeg")
        ffprobe = shutil.which("ffprobe")
        return {
            "available": bool(ffmpeg and ffprobe),
            "ffmpeg": ffmpeg,
            "ffprobe": ffprobe,
        }

    def validate(self, task):
        errors = []
        for key in ("inputs", "output"):
            if not task.get(key):
                errors.append(f"{key} is required")
        if task.get("fps", 24) <= 0:
            errors.append("fps must be positive")
        return errors

    @staticmethod
    def _concat_quote(path):
        # FFmpeg concat demuxer uses its own single-quote/backslash syntax,
        # not shell quoting. Keep this independent of shell=True.
        absolute = os.path.abspath(os.fspath(path))
        escaped = absolute.replace("\\\\", "\\\\\\\\").replace("'", "'\\\\''")
        return "file '" + escaped + "'\\n"

    def assemble(self, inputs, output, fps=24, audio_input=None):
        if not inputs:
            raise ValueError("at least one rendered segment is required")
        # Inputs must already share codec, dimensions, pixel format and time base.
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
        return self.assemble(
            task["inputs"], task["output"], task.get("fps", 24), task.get("audio_input")
        )
