"""FFmpeg/ffprobe adapter for deterministic assembly and media inspection."""
import json, shutil
from .command import run_tool, ToolUnavailable

class FFmpegAdapter:
    name="ffmpeg"
    def probe(self):
        return {"available":bool(shutil.which("ffmpeg") and shutil.which("ffprobe")),"ffmpeg":shutil.which("ffmpeg"),"ffprobe":shutil.which("ffprobe")}
    def validate(self, task):
        errors=[]
        for key in ("inputs","output"):
            if not task.get(key): errors.append(f"{key} is required")
        if task.get("fps",24)<=0: errors.append("fps must be positive")
        return errors
    def assemble(self, inputs, output, fps=24, audio_input=None):
        if not inputs: raise ValueError("at least one rendered segment is required")
        # Inputs must already share codec, dimensions, pixel format and time base for concat demuxer.
        import tempfile, os
        fd, listing=tempfile.mkstemp(prefix="ve-concat-",suffix=".txt",text=True)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as f:
                for path in inputs:
                    safe=os.path.abspath(path).replace("'","'\\''")
                    f.write("file '"+safe+"'\\n")
            argv=["ffmpeg","-hide_banner","-y","-f","concat","-safe","0","-i",listing]
            if audio_input: argv += ["-i",audio_input,"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-shortest"]
            else: argv += ["-map","0:v:0","-map","0:a?","-c","copy"]
            argv += ["-movflags","+faststart",output]
            return run_tool(argv)
        finally: os.unlink(listing)
    def inspect(self, artifact):
        raw=run_tool(["ffprobe","-v","error","-show_streams","-show_format","-of","json",artifact])
        return json.loads(raw["stdout"])
    def execute(self, task, workspace): return self.assemble(task["inputs"],task["output"],task.get("fps",24),task.get("audio_input"))
