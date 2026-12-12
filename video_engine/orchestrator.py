"""Resumable dependency-aware task runner with safe IDs and verified artifact receipts."""
from __future__ import annotations
import hashlib, json, os, re, time
from pathlib import Path
from typing import Callable, Any


class TaskError(RuntimeError):
    pass


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def stable_hash(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()


class TaskRunner:
    """Executes trusted installed handlers; model text is never executed as shell input.

    Handlers may return {"artifacts": [{"path": "relative/file", "sha256": "..."}]}.
    Artifact paths are confined to the job workspace and re-verified before a
    cached receipt is accepted.
    """

    _TASK_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")

    def __init__(self, workspace: str, handlers: dict[str, Callable[[dict, str], dict]]):
        self.root = Path(workspace).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.handlers = handlers
        self.receipts = self.root / "receipts"
        self.receipts.mkdir(exist_ok=True)

    def _inside_workspace(self, relative: str) -> Path:
        candidate = Path(relative)
        if candidate.is_absolute():
            raise TaskError(f"artifact path must be workspace-relative: {relative}")
        resolved = (self.root / candidate).resolve()
        if self.root not in resolved.parents:
            raise TaskError(f"path escapes job workspace: {relative}")
        return resolved

    def _verify_artifacts(self, output: Any) -> list[dict]:
        if not isinstance(output, dict):
            return []
        artifacts = output.get("artifacts", [])
        if artifacts is None:
            return []
        if not isinstance(artifacts, list):
            raise TaskError("handler output 'artifacts' must be a list")
        verified = []
        for item in artifacts:
            if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                raise TaskError("each artifact requires a workspace-relative path")
            path = self._inside_workspace(item["path"])
            if not path.is_file():
                raise TaskError(f"declared artifact is missing: {item['path']}")
            digest = sha256_file(str(path))
            expected = item.get("sha256")
            if expected and expected != digest:
                raise TaskError(f"artifact hash mismatch: {item['path']}")
            verified.append({"path": item["path"], "sha256": digest, "bytes": path.stat().st_size})
        return verified

    def _cached_receipt_valid(self, receipt: dict) -> bool:
        if receipt.get("status") != "success":
            return False
        try:
            actual = self._verify_artifacts(receipt.get("output", {}))
        except (OSError, TaskError):
            return False
        recorded = receipt.get("verified_artifacts", [])
        return actual == recorded

    @staticmethod
    def _write_receipt(path: Path, receipt: dict) -> None:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)

    def run(self, tasks: list[dict]) -> list[dict]:
        ids = [task.get("id") for task in tasks]
        if any(not isinstance(tid, str) or not self._TASK_ID.fullmatch(tid) for tid in ids):
            raise TaskError("task IDs must be safe 1-128 character filename tokens")
        if len(ids) != len(set(ids)):
            raise TaskError("task IDs must be present and unique")

        by_id = {task["id"]: task for task in tasks}
        for task in tasks:
            dependencies = task.get("depends_on", [])
            if not isinstance(dependencies, list) or any(not isinstance(dep, str) for dep in dependencies):
                raise TaskError(f"{task['id']}: depends_on must be a list of task IDs")
            missing = set(dependencies) - set(by_id)
            if missing:
                raise TaskError(f"{task['id']}: missing task dependencies {sorted(missing)}")

        done, pending, results = {}, set(ids), []
        while pending:
            ready = sorted(
                tid for tid in pending
                if set(by_id[tid].get("depends_on", [])) <= set(done)
            )
            if not ready:
                raise TaskError(f"cyclic task dependencies: {sorted(pending)}")

            for tid in ready:
                task = by_id[tid]
                kind = task.get("kind")
                handler = self.handlers.get(kind)
                if handler is None:
                    raise TaskError(f"no installed handler for capability {kind!r}")
                fingerprint = stable_hash({
                    "task": task,
                    "handler": kind,
                    "version": task.get("handler_version", "unversioned"),
                })
                receipt_path = self.receipts / (tid + ".json")
                if receipt_path.exists():
                    old = json.loads(receipt_path.read_text(encoding="utf-8"))
                    if old.get("fingerprint") == fingerprint and self._cached_receipt_valid(old):
                        done[tid] = old
                        results.append(old)
                        pending.remove(tid)
                        continue

                started = time.time()
                try:
                    output = handler(task, self.root.as_posix())
                    verified_artifacts = self._verify_artifacts(output)
                    receipt = {
                        "task_id": tid, "kind": kind, "fingerprint": fingerprint,
                        "status": "success", "started_at": started,
                        "finished_at": time.time(), "output": output,
                        "verified_artifacts": verified_artifacts,
                    }
                except Exception as exc:
                    receipt = {
                        "task_id": tid, "kind": kind, "fingerprint": fingerprint,
                        "status": "failed", "started_at": started,
                        "finished_at": time.time(), "error": repr(exc),
                    }
                    self._write_receipt(receipt_path, receipt)
                    raise TaskError(f"task {tid} failed: {exc}") from exc

                self._write_receipt(receipt_path, receipt)
                done[tid] = receipt
                results.append(receipt)
                pending.remove(tid)
        return results
