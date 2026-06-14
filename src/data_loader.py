from __future__ import annotations

import json
import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from src.config import (
    CONTROL_REVIEWS_FILE,
    CONTROL_STATUS_FILE,
    CONTROLS_FILE,
    CROSSWALK_MAPPINGS_FILE,
    DEFAULT_ORGANIZATION_ID,
    DEFAULT_STATUS,
    FRAMEWORK_TARGETS_FILE,
    FRAMEWORKS_FILE,
    PROGRESS_HISTORY_FILE,
    PROJECT_ROOT,
    RISK_SCORE_BY_STATUS,
    STATUS_OPTIONS,
    UPLOADS_DIR,
)
from src.crosswalk import is_crosswalk_adjusted


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def today() -> date:
    return datetime.now().date()


def load_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def load_frameworks() -> list[dict]:
    return load_json(FRAMEWORKS_FILE, [])


def load_controls(include_statuses: bool = True) -> list[dict]:
    controls = load_json(CONTROLS_FILE, [])
    if not include_statuses:
        return controls
    statuses = get_status_by_control_id()
    for control in controls:
        control["status"] = statuses.get(control["id"], {}).get("status", DEFAULT_STATUS)
        control["status_source"] = statuses.get(control["id"], {}).get("status_source", "manual")
    return controls


def load_crosswalk_mappings() -> list[dict]:
    return load_json(CROSSWALK_MAPPINGS_FILE, [])


def load_control_status_records() -> list[dict]:
    return load_json(CONTROL_STATUS_FILE, [])


def load_framework_targets() -> list[dict]:
    return load_json(FRAMEWORK_TARGETS_FILE, [])


def load_progress_history() -> list[dict]:
    return load_json(PROGRESS_HISTORY_FILE, [])


def load_control_reviews() -> list[dict]:
    return load_json(CONTROL_REVIEWS_FILE, [])


def get_reviews_for_control(control_id: str) -> list[dict]:
    return [review for review in load_control_reviews() if review.get("control_id") == control_id]


def review_count_by_control() -> dict[str, int]:
    counts: dict[str, int] = {}
    for review in load_control_reviews():
        control_id = review.get("control_id")
        if control_id:
            counts[control_id] = counts.get(control_id, 0) + 1
    return counts


def save_uploaded_review_file(control_id: str, uploaded_file) -> dict:
    safe_control_id = re.sub(r"[^A-Za-z0-9_.-]", "_", control_id)
    safe_name = re.sub(r"[^A-Za-z0-9_.-]", "_", uploaded_file.name)
    upload_dir = UPLOADS_DIR / safe_control_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{safe_name}"
    file_path.write_bytes(uploaded_file.getvalue())
    return {
        "name": uploaded_file.name,
        "path": str(file_path.relative_to(PROJECT_ROOT)),
        "size": len(uploaded_file.getvalue()),
        "type": uploaded_file.type,
    }


def save_control_review(
    control_id: str,
    reviewer_name: str,
    comment: str,
    uploaded_files: list[dict],
    status: str,
    status_source: str,
) -> dict:
    timestamp = utc_now()
    record = {
        "id": f"review:{control_id}:{uuid4().hex[:12]}",
        "control_id": control_id,
        "organization_id": DEFAULT_ORGANIZATION_ID,
        "reviewer_name": reviewer_name or "Anonymous reviewer",
        "comment": comment,
        "uploaded_files": uploaded_files,
        "status": status,
        "status_source": status_source,
        "created_at": timestamp,
    }
    records = load_control_reviews()
    records.append(record)
    write_json(CONTROL_REVIEWS_FILE, records)
    return record


def get_status_by_control_id() -> dict[str, dict]:
    return {record["control_id"]: record for record in load_control_status_records()}


def get_ai_reviewed_control_ids(status_records: list[dict] | None = None) -> set[str]:
    records = status_records if status_records is not None else load_control_status_records()
    return {
        record["control_id"]
        for record in records
        if record.get("status") == "AI Reviewed" or record.get("status_source") == "ai_review"
    }


def get_controls_by_framework(framework_id: str) -> list[dict]:
    return [control for control in load_controls() if control["framework_id"] == framework_id]


def get_control(control_id: str) -> dict | None:
    for control in load_controls():
        if control["id"] == control_id:
            return control
    return None


def get_control_by_code(framework_id: str, control_code: str) -> dict | None:
    for control in load_controls():
        if control["framework_id"] == framework_id and control["control_code"] == control_code:
            return control
    return None


def get_mappings_for_control(control_id: str) -> list[dict]:
    return [mapping for mapping in load_crosswalk_mappings() if mapping["source_control_id"] == control_id]


def get_mappings_for_target_control(control_id: str) -> list[dict]:
    return [mapping for mapping in load_crosswalk_mappings() if mapping["target_control_id"] == control_id]


def get_mappings_for_target_framework(target_framework_id: str) -> list[dict]:
    return [mapping for mapping in load_crosswalk_mappings() if mapping["target_framework_id"] == target_framework_id]


def set_control_status(control_id_value: str, status: str, status_source: str = "manual") -> None:
    if status not in STATUS_OPTIONS:
        raise ValueError(f"Unsupported status: {status}")

    records = load_control_status_records()
    existing = None
    for record in records:
        if record["control_id"] == control_id_value:
            existing = record
            break

    timestamp = utc_now()
    if existing:
        existing.update(
            {
                "status": status,
                "status_source": status_source,
                "last_updated": timestamp,
            }
        )
    else:
        records.append(
            {
                "id": f"status:{control_id_value}",
                "control_id": control_id_value,
                "organization_id": DEFAULT_ORGANIZATION_ID,
                "status": status,
                "status_source": status_source,
                "last_updated": timestamp,
            }
        )

    controls = load_controls(include_statuses=False)
    for control in controls:
        if control["id"] == control_id_value:
            control["status"] = status
            control["status_source"] = status_source
            control["updated_at"] = timestamp
            break

    write_json(CONTROL_STATUS_FILE, records)
    write_json(CONTROLS_FILE, controls)


def risk_score_for_controls(controls: list[dict]) -> float:
    if not controls:
        return 0.0
    return round(sum(RISK_SCORE_BY_STATUS.get(control.get("status", DEFAULT_STATUS), 25) for control in controls) / len(controls), 1)


def risk_tier(score: float) -> str:
    if score >= 85:
        return "Low risk"
    if score >= 70:
        return "Moderate risk"
    if score >= 50:
        return "Elevated risk"
    return "High risk"


def calculate_framework_compliance(framework_id: str, controls: list[dict] | None = None, status_records: list[dict] | None = None) -> dict[str, float | int]:
    controls = controls or load_controls()
    status_records = status_records if status_records is not None else load_control_status_records()
    ai_reviewed_ids = get_ai_reviewed_control_ids(status_records)
    framework_controls = [control for control in controls if control["framework_id"] == framework_id]
    total = len(framework_controls)
    approved = sum(1 for control in framework_controls if control["status"] == "Approved")
    ai_reviewed = sum(1 for control in framework_controls if control["id"] in ai_reviewed_ids)
    in_progress = sum(1 for control in framework_controls if control["status"] == "In Progress")
    submitted = sum(1 for control in framework_controls if control["status"] == "Submitted for Review")
    rejected = sum(1 for control in framework_controls if control["status"] == "Rejected")
    pending = sum(1 for control in framework_controls if control["status"] in {"Not Started", "Rejected"})
    return {
        "total": total,
        "approved": approved,
        "ai_reviewed": ai_reviewed,
        "pending": pending,
        "in_progress": in_progress,
        "submitted": submitted,
        "rejected": rejected,
        "direct_approval_pct": round((approved / total * 100) if total else 0, 1),
    }


def calculate_crosswalk_adjusted_compliance(
    framework_id: str,
    controls: list[dict] | None = None,
    mappings: list[dict] | None = None,
) -> dict[str, float | int]:
    controls = controls or load_controls()
    mappings = mappings or []
    framework_controls = [control for control in controls if control["framework_id"] == framework_id]
    total = len(framework_controls)
    direct_adjusted = {
        control["id"]
        for control in framework_controls
        if control["status"] == "Approved" or is_crosswalk_adjusted(control["status"])
    }
    approved_source_controls = {
        control["id"]
        for control in controls
        if control["status"] == "Approved"
    }
    projected_adjusted = {
        mapping["target_control_id"]
        for mapping in mappings
        if mapping["target_framework_id"] == framework_id
        and mapping["source_control_id"] in approved_source_controls
    }
    adjusted = len(direct_adjusted | projected_adjusted)
    return {
        "total": total,
        "adjusted": adjusted,
        "crosswalk_adjusted_pct": round((adjusted / total * 100) if total else 0, 1),
    }


def calculate_framework_certification(
    framework_id: str,
    controls: list[dict] | None = None,
    mappings: list[dict] | None = None,
    targets: list[dict] | None = None,
    status_records: list[dict] | None = None,
) -> dict[str, Any]:
    controls = controls or load_controls()
    mappings = mappings or []
    targets = targets if targets is not None else load_framework_targets()
    status_records = status_records if status_records is not None else load_control_status_records()
    compliance = calculate_framework_compliance(framework_id, controls, status_records)
    adjusted = calculate_crosswalk_adjusted_compliance(framework_id, controls, mappings)
    framework_controls = [control for control in controls if control["framework_id"] == framework_id]
    target = next((item for item in targets if item["framework_id"] == framework_id), {})
    target_date = target.get("target_certification_date")
    days_remaining = None
    if target_date:
        days_remaining = (date.fromisoformat(target_date) - today()).days
    readiness_score = risk_score_for_controls(framework_controls)
    weighted_readiness = 0
    for control in framework_controls:
        weighted_readiness += RISK_SCORE_BY_STATUS.get(control.get("status", DEFAULT_STATUS), 25)
    readiness_pct = round(weighted_readiness / len(framework_controls) if framework_controls else 0, 1)
    return {
        **compliance,
        "crosswalk_adjusted_pct": adjusted["crosswalk_adjusted_pct"],
        "risk_posture_score": readiness_score,
        "risk_tier": risk_tier(readiness_score),
        "certification_readiness_pct": readiness_pct,
        "target_certification_date": target_date,
        "days_remaining": days_remaining,
    }


def calculate_overall_compliance(controls: list[dict] | None = None, status_records: list[dict] | None = None) -> dict[str, float | int]:
    controls = controls or load_controls()
    status_records = status_records if status_records is not None else load_control_status_records()
    ai_reviewed_ids = get_ai_reviewed_control_ids(status_records)
    total = len(controls)
    approved = sum(1 for control in controls if control["status"] == "Approved")
    ai_reviewed = sum(1 for control in controls if control["id"] in ai_reviewed_ids)
    pending = sum(1 for control in controls if control["status"] in {"Not Started", "Rejected"})
    adjusted = sum(1 for control in controls if control["status"] == "Approved" or is_crosswalk_adjusted(control["status"]))
    return {
        "total": total,
        "approved": approved,
        "ai_reviewed": ai_reviewed,
        "pending": pending,
        "adjusted": adjusted,
        "direct_approval_pct": round((approved / total * 100) if total else 0, 1),
        "crosswalk_adjusted_pct": round((adjusted / total * 100) if total else 0, 1),
    }


def calculate_overall_risk_posture(controls: list[dict]) -> dict[str, Any]:
    score = risk_score_for_controls(controls)
    return {
        "score": score,
        "tier": risk_tier(score),
    }


def framework_name_by_id(frameworks: list[dict]) -> dict[str, str]:
    return {framework["id"]: framework["name"] for framework in frameworks}


def controls_by_id(controls: list[dict]) -> dict[str, dict]:
    return {control["id"]: control for control in controls}


def get_progress_points(framework_id: str, progress_history: list[dict]) -> dict[str, dict]:
    points = {}
    for item in progress_history:
        if item.get("framework_id") == framework_id:
            points[item["label"]] = item
    return points
