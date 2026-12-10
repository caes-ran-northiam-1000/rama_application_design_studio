"""Versioned, serializable project data model."""
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ProjectDocument:
    product_type: str = "Application"
    values: dict[str, Any] = field(default_factory=dict)
    extensions: dict[str, Any] = field(default_factory=dict)
    schema_version: int = 2

    def to_dict(self) -> dict[str, Any]:
        return {"schema_version": self.schema_version,
                "product_type": self.product_type,
                "values": self.values,
                "extensions": self.extensions}

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "ProjectDocument":
        # Accept the original flat JSON draft format for forward compatibility.
        if "values" not in payload:
            return cls(values=payload)
        values = payload["values"]
        if not isinstance(values, dict):
            raise ValueError("Project 'values' must be a JSON object.")
        extensions = payload.get("extensions", {})
        if not isinstance(extensions, dict):
            raise ValueError("Project 'extensions' must be a JSON object.")
        return cls(product_type=str(payload.get("product_type", "Application")),
                   values=values,
                   extensions=extensions,
                   schema_version=int(payload.get("schema_version", 1)))

