#!/usr/bin/env python3
"""assetforge.schema — minimal, dependency-free schema validation for recipes.

Supported: type (object|array|string|number|integer|boolean), properties/required/
additionalProperties, enum, min/max, items. Errors carry JSON-pointer-ish paths.
"""

PRIMITIVE_TYPES = ("string", "number", "integer", "boolean", "object", "array")


def validate(instance, schema, path="$") -> list:
    errors = []
    t = schema.get("type")
    if t == "object":
        if not isinstance(instance, dict):
            return [f"{path}: expected object, got {type(instance).__name__}"]
        for req in schema.get("required", []):
            if req not in instance:
                errors.append(f"{path}.{req}: required field missing")
        props = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for k in instance:
                if k not in props:
                    errors.append(f"{path}.{k}: unknown field")
        for k, sub in props.items():
            if k in instance:
                errors += validate(instance[k], sub, f"{path}.{k}")
    elif t == "array":
        if not isinstance(instance, list):
            return [f"{path}: expected array, got {type(instance).__name__}"]
        if "items" in schema:
            for i, v in enumerate(instance):
                errors += validate(v, schema["items"], f"{path}[{i}]")
    elif t == "string":
        if not isinstance(instance, str):
            return [f"{path}: expected string, got {type(instance).__name__}"]
        if "enum" in schema and instance not in schema["enum"]:
            errors.append(f"{path}: '{instance}' not in enum {schema['enum']}")
    elif t in ("number", "integer"):
        ok = isinstance(instance, (int, float)) and not isinstance(instance, bool)
        if t == "integer":
            ok = ok and float(instance).is_integer()
        if not ok:
            return [f"{path}: expected {t}, got {instance!r}"]
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")
    elif t == "boolean":
        if not isinstance(instance, bool):
            return [f"{path}: expected boolean, got {type(instance).__name__}"]
    elif t is None:
        pass  # unconstrained
    else:
        errors.append(f"{path}: unknown schema type '{t}'")
    return errors


# ---------------------------------------------------------------- recipe schema
PARAM_SPEC_SCHEMA = {
    "type": "object",
    "required": ["type"],
    "additionalProperties": False,
    "properties": {
        "type": {"type": "string", "enum": ["number", "integer", "string", "enum", "boolean"]},
        "default": {},
        "minimum": {"type": "number"},
        "maximum": {"type": "number"},
        "options": {"type": "array", "items": {"type": "string"}},
        "description": {"type": "string"},
    },
}

RECIPE_SCHEMA = {
    "type": "object",
    "required": [
        "recipe_id", "family", "semantic_purpose", "version", "parameters",
        "layers", "typography_rules", "material_rules", "design_languages",
        "behaviors", "renderer", "provenance", "limitations", "examples",
    ],
    "additionalProperties": False,
    "properties": {
        "recipe_id": {"type": "string"},
        "family": {"type": "string"},
        "semantic_purpose": {"type": "string"},
        "version": {"type": "string"},
        "parameters": {"type": "object"},          # name -> PARAM_SPEC (validated separately)
        "layers": {"type": "array", "items": {"type": "string"}},
        "typography_rules": {"type": "object"},
        "material_rules": {"type": "object"},
        "design_languages": {"type": "array", "items": {"type": "string"}},
        "behaviors": {"type": "array", "items": {"type": "string"}},
        "semantic_content": {"type": "object"},   # documents expected content keys (semantic side)
        "renderer": {"type": "string", "enum": ["pil", "fxkit", "mapkit", "pil+fxkit"]},
        "provenance": {"type": "object", "required": ["origin"]},
        "limitations": {"type": "array", "items": {"type": "string"}},
        "examples": {"type": "array", "items": {"type": "object"}},
    },
}


def validate_recipe(recipe: dict) -> list:
    errors = validate(recipe, RECIPE_SCHEMA)
    for name, spec in (recipe.get("parameters") or {}).items():
        errors += validate(spec, PARAM_SPEC_SCHEMA, f"$.parameters.{name}")
        if spec.get("type") == "enum" and not spec.get("options"):
            errors.append(f"$.parameters.{name}: enum requires options")
    return errors
