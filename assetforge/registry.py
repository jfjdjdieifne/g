#!/usr/bin/env python3
"""assetforge.registry — Parameterized Recipe Registry (Execution Order 11, Phase 2).

A recipe = GENERATIVE SPECIFICATION (schema-validated JSON) + a parameterized builder.
Finished compositions are NEVER stored as templates. Semantic meaning (content) is
passed separately from visual implementation (parameters). Every build is driven by
explicit parameters + a deterministic seed.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from dataclasses import dataclass, field

import numpy as np

from . import schema

RECIPES_DIR = os.path.join(os.path.dirname(__file__), "recipes")


class RecipeError(ValueError):
    pass


@dataclass
class BuildHandle:
    recipe_id: str
    params: dict
    content: dict
    seed: int
    recipe: dict
    rng: np.random.Generator = field(repr=False, default=None)

    def __post_init__(self):
        if self.rng is None:
            self.rng = np.random.default_rng(self.seed)


class RecipeRegistry:
    def __init__(self):
        self.recipes: dict = {}
        self.builders: dict = {}

    # ---------------------------------------------------------------- loading
    def add(self, recipe: dict) -> None:
        errors = schema.validate_recipe(recipe)
        if errors:
            raise RecipeError("invalid recipe:\n  " + "\n  ".join(errors))
        rid = recipe["recipe_id"]
        if rid in self.recipes:
            raise RecipeError(f"duplicate recipe_id: {rid}")
        self.recipes[rid] = recipe

    def load_dir(self, path: str = RECIPES_DIR) -> None:
        for fn in sorted(os.listdir(path)):
            if fn.endswith(".json"):
                with open(os.path.join(path, fn)) as f:
                    self.add(json.load(f))

    def register_builder(self, recipe_id: str, fn) -> None:
        if recipe_id not in self.recipes:
            raise RecipeError(f"builder for unknown recipe: {recipe_id}")
        self.builders[recipe_id] = fn

    def builder(self, recipe_id: str):
        def deco(fn):
            self.register_builder(recipe_id, fn)
            return fn
        return deco

    # ---------------------------------------------------------------- queries
    def get(self, recipe_id: str) -> dict:
        return self.recipes[recipe_id]

    def all_ids(self):
        return sorted(self.recipes)

    # ---------------------------------------------------------------- create/build
    def resolve_params(self, recipe_id: str, user_params: dict | None = None) -> dict:
        spec_map = self.recipes[recipe_id]["parameters"]
        user_params = user_params or {}
        for k in user_params:
            if k not in spec_map:
                raise RecipeError(f"{recipe_id}: unknown parameter '{k}'")
        resolved = {}
        for name, spec in spec_map.items():
            if name in user_params:
                v = user_params[name]
            elif "default" in spec:
                v = spec["default"]
            else:
                raise RecipeError(f"{recipe_id}: parameter '{name}' has no default and was not provided")
            v = self._check_param(recipe_id, name, spec, v)
            resolved[name] = v
        return resolved

    @staticmethod
    def _check_param(recipe_id, name, spec, v):
        t = spec["type"]
        if t in ("number", "integer"):
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                raise RecipeError(f"{recipe_id}.{name}: expected {t}, got {v!r}")
            if t == "integer" and not float(v).is_integer():
                raise RecipeError(f"{recipe_id}.{name}: expected integer, got {v!r}")
            if "minimum" in spec and v < spec["minimum"]:
                raise RecipeError(f"{recipe_id}.{name}: {v} below minimum {spec['minimum']}")
            if "maximum" in spec and v > spec["maximum"]:
                raise RecipeError(f"{recipe_id}.{name}: {v} above maximum {spec['maximum']}")
            return int(v) if t == "integer" else float(v)
        if t == "enum":
            if v not in spec.get("options", []):
                raise RecipeError(f"{recipe_id}.{name}: '{v}' not in {spec.get('options')}")
            return v
        if t == "string":
            if not isinstance(v, str):
                raise RecipeError(f"{recipe_id}.{name}: expected string, got {v!r}")
            return v
        if t == "boolean":
            if not isinstance(v, bool):
                raise RecipeError(f"{recipe_id}.{name}: expected boolean, got {v!r}")
            return v
        return v

    def create(self, recipe_id: str, params: dict | None = None,
               content: dict | None = None, seed: int = 0) -> BuildHandle:
        if recipe_id not in self.recipes:
            raise RecipeError(f"unknown recipe: {recipe_id}")
        resolved = self.resolve_params(recipe_id, params)
        return BuildHandle(recipe_id=recipe_id, params=resolved,
                           content=content or {}, seed=int(seed),
                           recipe=self.recipes[recipe_id])

    def render(self, handle: BuildHandle) -> dict:
        """Build the asset. Returns {image, report, handle}. Pure function of handle."""
        fn = self.builders.get(handle.recipe_id)
        if fn is None:
            raise RecipeError(f"no builder registered for {handle.recipe_id}")
        out = fn(handle.params, handle.content, handle.seed, handle.rng)
        out["handle"] = handle
        return out

    # ---------------------------------------------------------------- evidence helpers
    @staticmethod
    def png_bytes(image) -> bytes:
        buf = io.BytesIO()
        image.save(buf, "PNG")
        return buf.getvalue()

    @staticmethod
    def fingerprint(image) -> str:
        return hashlib.sha256(RecipeRegistry.png_bytes(image)).hexdigest()


def default_registry() -> RecipeRegistry:
    reg = RecipeRegistry()
    reg.load_dir()
    from . import builders  # noqa: F401  (registers all builders on import)
    builders.register_all(reg)
    return reg
