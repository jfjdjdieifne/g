import tempfile
import unittest
from pathlib import Path

from video_engine.orchestrator import TaskRunner, TaskError


class RunnerTests(unittest.TestCase):
    def test_dependency_order_and_resume(self):
        calls = []

        def handle(task, root):
            calls.append(task["id"])
            return {"ok": True}

        with tempfile.TemporaryDirectory() as directory:
            runner = TaskRunner(directory, {"mock": handle})
            tasks = [
                {"id": "b", "kind": "mock", "depends_on": ["a"]},
                {"id": "a", "kind": "mock"},
            ]
            runner.run(tasks)
            runner.run(tasks)
            self.assertEqual(calls, ["a", "b"])

    def test_cycle_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            runner = TaskRunner(directory, {"mock": lambda task, root: {}})
            tasks = [
                {"id": "a", "kind": "mock", "depends_on": ["b"]},
                {"id": "b", "kind": "mock", "depends_on": ["a"]},
            ]
            with self.assertRaisesRegex(TaskError, "cyclic"):
                runner.run(tasks)

    def test_missing_dependency_is_reported_precisely(self):
        with tempfile.TemporaryDirectory() as directory:
            runner = TaskRunner(directory, {"mock": lambda task, root: {}})
            with self.assertRaisesRegex(TaskError, "missing task dependencies"):
                runner.run([{"id": "a", "kind": "mock", "depends_on": ["absent"]}])

    def test_task_id_cannot_escape_receipts_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            runner = TaskRunner(directory, {"mock": lambda task, root: {}})
            with self.assertRaisesRegex(TaskError, "safe"):
                runner.run([{"id": "../outside", "kind": "mock"}])

    def test_cached_artifact_is_rebuilt_if_missing(self):
        calls = []

        def handle(task, root):
            calls.append(task["id"])
            output = Path(root) / "renders" / "shot.mp4"
            output.parent.mkdir(exist_ok=True)
            output.write_bytes(b"encoded-video")
            return {"artifacts": [{"path": "renders/shot.mp4"}]}

        with tempfile.TemporaryDirectory() as directory:
            runner = TaskRunner(directory, {"render": handle})
            tasks = [{"id": "render-shot", "kind": "render"}]
            runner.run(tasks)
            (Path(directory) / "renders" / "shot.mp4").unlink()
            runner.run(tasks)
            self.assertEqual(calls, ["render-shot", "render-shot"])

    def test_artifact_path_cannot_escape_workspace(self):
        with tempfile.TemporaryDirectory() as directory:
            runner = TaskRunner(
                directory,
                {"mock": lambda task, root: {"artifacts": [{"path": "../outside.mp4"}]}},
            )
            with self.assertRaisesRegex(TaskError, "escapes"):
                runner.run([{"id": "render", "kind": "mock"}])


if __name__ == "__main__":
    unittest.main()
