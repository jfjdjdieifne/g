"""Adapter to the repository's existing Three.js/Chromium scene renderer."""
from pathlib import Path
import shutil
from .command import run_tool

class ChromiumSceneAdapter:
    name="chromium_scene"
    def __init__(self, project_root): self.project=Path(project_root).resolve()
    def probe(self):
        return {"available":(self.project/"tools/build_scene.py").is_file() and bool(shutil.which("python3")),"renderer":"repository build_scene.py + Playwright Chromium"}
    def validate(self,task):
        errors=[]; config=(self.project/task.get("scene_config","" )).resolve()
        try: config.relative_to(self.project)
        except ValueError: errors.append("scene_config must stay inside youtube_documentary project")
        if not config.is_file(): errors.append(f"scene config not found: {config}")
        return errors
    def execute(self,task,workspace):
        errors=self.validate(task)
        if errors: raise ValueError("; ".join(errors))
        argv=["python3",str(self.project/"tools/build_scene.py"),str((self.project/task["scene_config"]).resolve())]
        if task.get("output_name"): argv += ["--output",task["output_name"]]
        return run_tool(argv,timeout=int(task.get("timeout_seconds",7200)))
    def inspect(self,artifact): return {"artifact":artifact,"exists":Path(artifact).is_file()}
