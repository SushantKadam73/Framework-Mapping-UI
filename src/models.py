from dataclasses import dataclass, field
from typing import Any


@dataclass
class Framework:
    id: str
    name: str
    version: str
    category: str
    source: str
    source_url: str


@dataclass
class Control:
    id: str
    framework_id: str
    control_code: str
    title: str
    description: str
    family: str
    level: str = ""
    status: str = "Not Started"
    owner: str = ""
    created_at: str = ""
    updated_at: str = ""
    mapped_controls_count: int = 0
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class CrosswalkMapping:
    id: str
    source_framework_id: str
    source_control_id: str
    target_framework_id: str
    target_control_id: str
    mapping_type: str
    confidence: float
    rationale: str
    source: str


@dataclass
class ControlStatus:
    id: str
    control_id: str
    organization_id: str
    status: str
    status_source: str
    last_updated: str
