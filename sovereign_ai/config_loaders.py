from pathlib import Path
from typing import Any, Literal

import yaml


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError(f"Expected mapping in {path}")
    return data


def resolve_models_config_path(root: Path) -> Path:
    local = root / "config" / "models.yaml"
    example = root / "config" / "models.example.yaml"
    path = local if local.is_file() else example
    if not path.is_file():
        raise FileNotFoundError("Missing config/models.yaml and models.example.yaml")
    return path


def models_config_source(root: Path) -> Literal["models.yaml", "models.example.yaml"]:
    local = root / "config" / "models.yaml"
    if local.is_file():
        return "models.yaml"
    return "models.example.yaml"


def load_models_config(root: Path) -> dict[str, Any]:
    return load_yaml(resolve_models_config_path(root))


def load_rag_config(root: Path) -> dict[str, Any]:
    path = root / "config" / "rag.yaml"
    if not path.is_file():
        raise FileNotFoundError("Missing config/rag.yaml")
    return load_yaml(path)