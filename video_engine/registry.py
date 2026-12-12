"""Capability registry distinguishes discovered, runnable and quality-verified tools."""
from __future__ import annotations
from pathlib import Path
from typing import Any

from .adapters.ffmpeg import FFmpegAdapter
from .adapters.blender import BlenderAdapter
from .adapters.chromium_scene import ChromiumSceneAdapter
from .adapters.webgl_profile import WebGLProfileAdapter


class CapabilityRegistry:
    def __init__(self):
        self.adapters = {}
        self.records = {}

    def register(self, adapter):
        if adapter.name in self.adapters:
            raise ValueError(f"duplicate adapter {adapter.name}")
        self.adapters[adapter.name] = adapter

    def probe_all(self) -> dict[str, Any]:
        result = {}
        for name, adapter in self.adapters.items():
            try:
                probe = adapter.probe()
                status = "runnable" if probe.get("available") else "unavailable"
            except Exception as exc:
                probe = {"error": repr(exc)}
                status = "probe_failed"
            self.records[name] = {"status": status, "probe": probe}
            result[name] = self.records[name]
        return result

    def mark_quality_verified(self, name, evidence: dict):
        if name not in self.records or self.records[name]["status"] != "runnable":
            raise ValueError("capability must pass runtime probe first")
        required = {"artifact", "reviewed_by", "reviewed_at", "findings"}
        if not required <= set(evidence):
            raise ValueError(f"verification evidence missing {sorted(required-set(evidence))}")
        self.records[name] = {
            **self.records[name], "status": "quality_verified", "quality_evidence": evidence
        }

    def require(self, name, minimum="runnable"):
        rank = {"unavailable": 0, "probe_failed": 0, "discovered": 1, "runnable": 2, "quality_verified": 3}
        record = self.records.get(name)
        if not record or rank.get(record["status"], 0) < rank[minimum]:
            raise RuntimeError(f"capability {name!r} has not met {minimum} gate")
        return self.adapters[name]


def default_registry(repo_root=None):
    root = Path(repo_root or Path(__file__).resolve().parents[1]).resolve()
    r = CapabilityRegistry()
    r.register(FFmpegAdapter())
    r.register(BlenderAdapter())
    r.register(ChromiumSceneAdapter(root / "youtube_documentary"))
    r.register(WebGLProfileAdapter(root))
    return r
