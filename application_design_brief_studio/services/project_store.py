"""Safe local JSON persistence for studio projects."""
import json
import os
from pathlib import Path

from ..models import ProjectDocument
from ..schema import SECTIONS

CURRENT_SCHEMA_VERSION = 2
FIELD_SPECS = {spec["key"]: spec for _, _, section in SECTIONS for spec in section}


def save_project(path: Path, project: ProjectDocument) -> None:
    atomic_write_text(path, json.dumps(project.to_dict(), indent=2, ensure_ascii=False) + "\n")


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = path.with_suffix(path.suffix + ".tmp")
    try:
        temp_path.write_text(content, encoding="utf-8")
        with temp_path.open("rb") as stream:
            os.fsync(stream.fileno())
        os.replace(temp_path, path)
    finally:
        if temp_path.exists():
            temp_path.unlink()


def load_project(path: Path) -> ProjectDocument:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Project file must contain a JSON object.")
    project = ProjectDocument.from_dict(payload)
    if project.schema_version > CURRENT_SCHEMA_VERSION:
        raise ValueError(
            f"This project uses schema version {project.schema_version}, "
            f"but this studio supports version {CURRENT_SCHEMA_VERSION}. "
            "Update the studio before opening it."
        )
    if project.schema_version < 1:
        raise ValueError(f"Unsupported project schema version: {project.schema_version}.")
    if not project.product_type.strip():
        raise ValueError("Project 'product_type' must not be empty.")

    clean_values: dict = {}
    extensions = dict(project.extensions)
    for key, value in project.values.items():
        spec = FIELD_SPECS.get(key)
        if spec is None:
            extensions[key] = value
            continue
        kind = spec["kind"]
        if kind == "checks":
            if isinstance(value, list):  # Previous project format.
                selected, recommended = value, False
            elif isinstance(value, dict):
                selected, recommended = value.get("selected", []), value.get("recommended", False)
            else:
                raise ValueError(f"Project field '{spec['label']}' must contain a selection list.")
            if not isinstance(selected, list) or any(not isinstance(item, str) for item in selected):
                raise ValueError(f"Project field '{spec['label']}' has invalid selected values.")
            if not isinstance(recommended, bool):
                raise ValueError(f"Project field '{spec['label']}' has an invalid recommendation status.")
            clean_values[key] = {"selected": list(dict.fromkeys(selected)), "recommended": recommended}
        elif kind in ("combo", "guided"):
            if isinstance(value, str):  # Previous project format.
                clean_values[key] = {"choice": value, "custom": "", "detail": "", "recommended": False}
            elif isinstance(value, dict):
                choice = value.get("choice", "")
                custom = value.get("custom", "")
                detail = value.get("detail", "")
                recommended = value.get("recommended", False)
                if not all(isinstance(item, str) for item in (choice, custom, detail)) or not isinstance(recommended, bool):
                    raise ValueError(f"Project field '{spec['label']}' has invalid choice data.")
                clean_values[key] = {"choice": choice, "custom": custom, "detail": detail,
                                     "recommended": recommended}
            else:
                raise ValueError(f"Project field '{spec['label']}' must contain a choice.")
        elif kind == "number":
            if value == "":
                clean_values[key] = ""
            elif isinstance(value, int) and not isinstance(value, bool) and value >= 0:
                clean_values[key] = value
            else:
                raise ValueError(f"Project field '{spec['label']}' must be a non-negative whole number.")
        else:
            if not isinstance(value, str):
                raise ValueError(f"Project field '{spec['label']}' must be text.")
            clean_values[key] = value

    # Fill omitted fields from the current schema so opening a partial or older
    # project can never carry values across from the project already on screen.
    for _, _, fields in SECTIONS:
        for spec in fields:
            if spec["key"] not in clean_values:
                if spec["kind"] == "checks":
                    clean_values[spec["key"]] = {"selected": list(spec.get("default", [])),
                                                   "recommended": bool(spec.get("recommendation"))}
                elif spec["kind"] in ("combo", "guided") and spec.get("recommendation_reason"):
                    clean_values[spec["key"]] = {"choice": spec["default"], "custom": "",
                                                   "detail": "", "recommended": True}
                else:
                    clean_values[spec["key"]] = spec["default"]
    project.values = clean_values
    project.extensions = extensions
    project.schema_version = CURRENT_SCHEMA_VERSION
    return project

