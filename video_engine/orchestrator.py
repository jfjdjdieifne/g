"""Resumable dependency-aware task runner with atomic receipts and content hashes."""
from __future__ import annotations
import hashlib, json, os, subprocess, time
from pathlib import Path
from typing import Callable, Any

class TaskError(RuntimeError): pass

def sha256_file(path: str) -> str:
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

def stable_hash(value: Any) -> str:
    raw=json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()

class TaskRunner:
    """Executes declared tasks only; task handlers are trusted installed code, never model shell text."""
    def __init__(self, workspace: str, handlers: dict[str,Callable[[dict,str],dict]]):
        self.root=Path(workspace).resolve(); self.root.mkdir(parents=True,exist_ok=True)
        self.handlers=handlers; self.receipts=self.root/"receipts"; self.receipts.mkdir(exist_ok=True)
    def _inside_workspace(self, relative: str) -> Path:
        p=(self.root/relative).resolve()
        if self.root not in p.parents and p!=self.root: raise TaskError(f"path escapes job workspace: {relative}")
        return p
    def run(self, tasks: list[dict]) -> list[dict]:
        ids=[t.get("id") for t in tasks]
        if None in ids or len(ids)!=len(set(ids)): raise TaskError("task IDs must be present and unique")
        by_id={t["id"]:t for t in tasks}; done={}; pending=set(ids); results=[]
        while pending:
            ready=sorted(tid for tid in pending if set(by_id[tid].get("depends_on",[]))<=set(done))
            if not ready: raise TaskError(f"cyclic or missing task dependencies: {sorted(pending)}")
            for tid in ready:
                task=by_id[tid]; missing=set(task.get("depends_on",[]))-set(by_id)
                if missing: raise TaskError(f"{tid}: missing dependencies {sorted(missing)}")
                kind=task.get("kind"); handler=self.handlers.get(kind)
                if handler is None: raise TaskError(f"no installed handler for capability {kind!r}")
                fingerprint=stable_hash({"task":task,"handler":kind,"version":task.get("handler_version","unversioned")})
                receipt_path=self.receipts/(tid+".json")
                if receipt_path.exists():
                    old=json.loads(receipt_path.read_text())
                    if old.get("fingerprint")==fingerprint and old.get("status")=="success":
                        done[tid]=old; results.append(old); pending.remove(tid); continue
                started=time.time()
                try:
                    output=handler(task,self.root.as_posix())
                    receipt={"task_id":tid,"kind":kind,"fingerprint":fingerprint,"status":"success","started_at":started,"finished_at":time.time(),"output":output}
                except Exception as exc:
                    receipt={"task_id":tid,"kind":kind,"fingerprint":fingerprint,"status":"failed","started_at":started,"finished_at":time.time(),"error":repr(exc)}
                    tmp=receipt_path.with_suffix(".tmp"); tmp.write_text(json.dumps(receipt,indent=2)); os.replace(tmp,receipt_path)
                    raise TaskError(f"task {tid} failed: {exc}") from exc
                tmp=receipt_path.with_suffix(".tmp"); tmp.write_text(json.dumps(receipt,indent=2)); os.replace(tmp,receipt_path)
                done[tid]=receipt; results.append(receipt); pending.remove(tid)
        return results
