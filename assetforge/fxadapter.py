#!/usr/bin/env python3
"""assetforge.fxadapter — safe, read-only reuse of the proven WWI engine code.

NEVER modifies the snapshot at engine_src/explainer_engine (WWI source, protected).
Only ensures the runtime symlink the original code expects
(/home/user/engine/assets -> snapshot/assets) and exposes the modules.
"""
import importlib
import os
import sys

SNAPSHOT = "/home/user/video_studio/engine_src/explainer_engine"
ASSETS_LINK = "/home/user/engine/assets"
ASSETS_TARGET = os.path.join(SNAPSHOT, "assets")


def ensure() -> None:
    os.makedirs(os.path.dirname(ASSETS_LINK), exist_ok=True)
    if not os.path.exists(ASSETS_LINK):
        os.symlink(ASSETS_TARGET, ASSETS_LINK)
    if SNAPSHOT not in sys.path:
        sys.path.insert(0, SNAPSHOT)


def fxkit():
    ensure()
    return importlib.import_module("fxkit")


def mapkit():
    ensure()
    return importlib.import_module("mapkit")
