from __future__ import annotations

import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRAMEWORKS_DIR = PROJECT_ROOT / "Frameworks"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SEED_DIR = PROJECT_ROOT / "data" / "seed"

STATUS_OPTIONS = [
    "Not Started",
    "In Progress",
    "Submitted for Review",
    "AI Reviewed",
    "Approved",
    "Rejected",
    "Satisfied by Crosswalk",
    "Partially Satisfied by Crosswalk",
    "Related Evidence Available",
]
DEFAULT_STATUS = "Not Started"

FRAMEWORK_METADATA = {
    "nist_sp_800_53": {
        "file": "NIST SP 800 53.json",
        "name": "NIST SP 800-53",
        "version": "Rev 4",
        "category": "cybersecurity",
        "source": "OSA local copy",
        "source_url": "Frameworks/NIST SP 800 53.json",
        "target_days": 90,
    },
    "nist_csf_2": {
        "file": "nist-csf-2.json",
        "name": "NIST Cybersecurity Framework 2.0",
        "version": "2.0",
        "category": "cybersecurity",
        "source": "OSA local copy",
        "source_url": "Frameworks/nist-csf-2.json",
        "target_days": 120,
    },
    "pci_dss_v4": {
        "file": "pci-dss-v4.json",
        "name": "PCI DSS v4",
        "version": "v4.0.1",
        "category": "cybersecurity",
        "source": "OSA local copy",
        "source_url": "Frameworks/pci-dss-v4.json",
        "target_days": 150,
    },
    "cis_controls_v8": {
        "file": "cis-controls-v8.json",
        "name": "CIS Controls v8",
        "version": "v8",
        "category": "cybersecurity",
        "source": "OSA local copy",
        "source_url": "Frameworks/cis-controls-v8.json",
        "target_days": 180,
    },
    "nist_ai_rmf": {
        "file": None,
        "name": "NIST AI Risk Management Framework",
        "version": "1.0",
        "category": "ai_governance",
        "source": "Phase 1 placeholder",
        "source_url": "manual_research_needed",
        "target_days": 210,
    },
    "aiuc1": {
        "file": None,
        "name": "AIUC-1",
        "version": "1",
        "category": "ai_governance",
        "source": "Phase 1 placeholder",
        "source_url": "https://www.aiuc-1.com/crosswalks",
        "target_days": 240,
    },
}

APPROVED_NIST_CONTROLS = {"AC-02", "AU-02", "CM-02", "IR-04", "PM-11", "RA-05", "SA-04", "SC-07"}
AI_REVIEWED_NIST_CONTROLS = {"AC-02", "CM-02", "RA-05"}
IN_PROGRESS_NIST_CONTROLS = {"AC-03", "AU-06", "CM-06", "IR-08", "RA-03", "SC-12"}
SUBMITTED_NIST_CONTROLS = {"AC-17", "CM-03", "IR-06"}
REJECTED_NIST_CONTROLS = {"SI-03"}

RISK_SCORE_BY_STATUS = {
    "Approved": 100,
    "AI Reviewed": 85,
    "Submitted for Review": 70,
    "In Progress": 45,
    "Not Started": 25,
    "Rejected": 0,
    "Satisfied by Crosswalk": 75,
    "Partially Satisfied by Crosswalk": 45,
    "Related Evidence Available": 35,
}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def today() -> date:
    return datetime.now().date()


def control_id(framework_id: str, control_code: str) -> str:
    return f"{framework_id}:{control_code}"


def mapping_id(source_framework_id: str, source_control_code: str, target_framework_id: str, target_control_code: str) -> str:
    raw = f"{source_framework_id}:{source_control_code}-> {target_framework_id}:{target_control_code}"
    return "mapping:" + "".join(ch if ch.isalnum() else "_" for ch in raw).strip("_")


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def coverage_to_mapping_type(coverage_pct: int) -> str:
    if coverage_pct >= 85:
        return "equivalent"
    if coverage_pct >= 40:
        return "partial"
    return "related"


def derive_family(control_code: str, title: str) -> str:
    if control_code.startswith("CIS"):
        first = control_code.split()[1] if len(control_code.split()) > 1 else "General"
        return f"CIS Control {first}"
    if "." in control_code:
        return control_code.split(".", 1)[0]
    if "-" in control_code:
        return control_code.split("-", 1)[0]
    return title.split()[0] if title else "General"


def risk_score_for_controls(controls: list[dict]) -> float:
    if not controls:
        return 0
    return round(sum(RISK_SCORE_BY_STATUS.get(control.get("status", DEFAULT_STATUS), 25) for control in controls) / len(controls), 1)


def load_raw_framework(framework_id: str) -> dict | None:
    file_name = FRAMEWORK_METADATA[framework_id]["file"]
    if not file_name:
        return None
    return read_json(FRAMEWORKS_DIR / file_name)


def normalize_nist_800_53(raw: dict, timestamp: str) -> list[dict]:
    controls = []
    for item in raw.get("controls", []):
        code = str(item.get("id", "")).strip()
        if not code:
            continue
        level_parts = []
        if item.get("baseline_low"):
            level_parts.append("Low")
        if item.get("baseline_moderate"):
            level_parts.append("Moderate")
        if item.get("baseline_high"):
            level_parts.append("High")
        description = (item.get("description") or "").strip()
        supplemental = (item.get("supplemental_guidance") or "").strip()
        controls.append(
            {
                "id": control_id("nist_sp_800_53", code),
                "framework_id": "nist_sp_800_53",
                "control_code": code,
                "title": (item.get("name") or code).strip(),
                "description": "\n\n".join(part for part in [description, supplemental] if part),
                "family": (item.get("family_name") or item.get("family") or "General").strip(),
                "level": ", ".join(level_parts),
                "status": DEFAULT_STATUS,
                "owner": "",
                "created_at": timestamp,
                "updated_at": timestamp,
            }
        )
    return controls


def normalize_clause_framework(raw: dict, framework_id: str, timestamp: str) -> list[dict]:
    controls = []
    for clause in raw.get("clauses", []):
        code = str(clause.get("id", "")).strip()
        if not code:
            continue
        title = (clause.get("title") or code).strip()
        rationale = (clause.get("rationale") or "").strip()
        gaps = (clause.get("gaps") or "").strip()
        controls.append(
            {
                "id": control_id(framework_id, code),
                "framework_id": framework_id,
                "control_code": code,
                "title": title,
                "description": "\n\n".join(part for part in [title, rationale, gaps] if part),
                "family": derive_family(code, title),
                "level": f"Coverage {clause.get('coverage_pct', 0)}%",
                "status": DEFAULT_STATUS,
                "owner": "",
                "created_at": timestamp,
                "updated_at": timestamp,
            }
        )
    return controls


def normalize_ai_frameworks(timestamp: str) -> list[dict]:
    controls = []
    nist_ai_controls = [
        ("GOVERN-1.1", "AI governance program", "Govern", "Establish governance processes for AI risk management."),
        ("MAP-1.1", "Context and impacts", "Map", "Identify intended purpose, benefits, risks, and impacts of AI systems."),
        ("MEASURE-1.1", "Assess AI risks", "Measure", "Use qualitative and quantitative methods to assess AI risks."),
        ("MANAGE-1.1", "Prioritize and treat AI risks", "Manage", "Prioritize, treat, monitor, and respond to AI risks."),
    ]
    for code, title, family, description in nist_ai_controls:
        controls.append(
            {
                "id": control_id("nist_ai_rmf", code),
                "framework_id": "nist_ai_rmf",
                "control_code": code,
                "title": title,
                "description": description,
                "family": family,
                "level": "Research Preview",
                "status": DEFAULT_STATUS,
                "owner": "",
                "created_at": timestamp,
                "updated_at": timestamp,
            }
        )

    aiuc_controls = [
        ("AIUC-1-GOV-01", "AI governance controls", "Governance", "Placeholder AIUC-1 governance control requiring validation."),
        ("AIUC-1-TRUST-01", "Trustworthy AI controls", "Trustworthiness", "Placeholder AIUC-1 trustworthiness control requiring validation."),
        ("AIUC-1-SAFETY-01", "AI safety controls", "Safety", "Placeholder AIUC-1 safety control requiring validation."),
    ]
    for code, title, family, description in aiuc_controls:
        controls.append(
            {
                "id": control_id("aiuc1", code),
                "framework_id": "aiuc1",
                "control_code": code,
                "title": title,
                "description": description,
                "family": family,
                "level": "Research Preview",
                "status": DEFAULT_STATUS,
                "owner": "",
                "created_at": timestamp,
                "updated_at": timestamp,
            }
        )
    return controls


def build_frameworks() -> list[dict]:
    frameworks = []
    for framework_id, metadata in FRAMEWORK_METADATA.items():
        raw = load_raw_framework(framework_id)
        version = metadata["version"]
        if raw:
            version = raw.get("version") or metadata.get("version") or version
        frameworks.append(
            {
                "id": framework_id,
                "name": metadata["name"],
                "version": version,
                "category": metadata["category"],
                "source": metadata["source"],
                "source_url": metadata["source_url"],
            }
        )
    return frameworks


def build_framework_targets(frameworks: list[dict], current_date: date) -> list[dict]:
    targets = []
    for framework in frameworks:
        framework_id = framework["id"]
        target_date = current_date + timedelta(days=FRAMEWORK_METADATA[framework_id]["target_days"])
        targets.append(
            {
                "framework_id": framework_id,
                "target_certification_date": target_date.isoformat(),
                "target_days": FRAMEWORK_METADATA[framework_id]["target_days"],
            }
        )
    return targets


def build_mappings(nist_controls: list[dict], all_controls: list[dict]) -> list[dict]:
    controls_by_id = {control["id"]: control for control in all_controls}
    mappings = []
    seen = set()

    for framework_id in ["nist_csf_2", "pci_dss_v4", "cis_controls_v8"]:
        raw = load_raw_framework(framework_id)
        if not raw:
            continue
        for clause in raw.get("clauses", []):
            target_code = str(clause.get("id", "")).strip()
            target_control = controls_by_id.get(control_id(framework_id, target_code))
            if not target_control:
                continue
            coverage_pct = int(clause.get("coverage_pct") or 0)
            for source_code in clause.get("controls", []):
                source_code = str(source_code).strip()
                if source_code not in {control["control_code"] for control in nist_controls}:
                    continue
                key = (source_code, framework_id, target_code)
                if key in seen:
                    continue
                seen.add(key)
                mappings.append(
                    {
                        "id": mapping_id("nist_sp_800_53", source_code, framework_id, target_code),
                        "source_framework_id": "nist_sp_800_53",
                        "source_control_id": control_id("nist_sp_800_53", source_code),
                        "target_framework_id": framework_id,
                        "target_control_id": control_id(framework_id, target_code),
                        "mapping_type": coverage_to_mapping_type(coverage_pct),
                        "confidence": round(coverage_pct / 100, 2),
                        "rationale": clause.get("rationale") or target_control["description"],
                        "source": "OSA",
                    }
                )

    ai_preview_mappings = [
        ("AC-02", "AI governance mappings need validation before audit use."),
        ("CM-02", "Configuration management evidence may support AI system change control."),
        ("RA-05", "Risk assessment practices can inform AI risk management."),
        ("IR-04", "Incident response practices can inform AI safety response."),
    ]
    ai_targets = [
        ("nist_ai_rmf", "MAP-1.1"),
        ("nist_ai_rmf", "MANAGE-1.1"),
        ("aiuc1", "AIUC-1-GOV-01"),
        ("aiuc1", "AIUC-1-SAFETY-01"),
    ]
    for source_code, rationale in ai_preview_mappings:
        for target_framework_id, target_code in ai_targets:
            key = (source_code, target_framework_id, target_code)
            if key in seen:
                continue
            seen.add(key)
            mappings.append(
                {
                    "id": mapping_id("nist_sp_800_53", source_code, target_framework_id, target_code),
                    "source_framework_id": "nist_sp_800_53",
                    "source_control_id": control_id("nist_sp_800_53", source_code),
                    "target_framework_id": target_framework_id,
                    "target_control_id": control_id(target_framework_id, target_code),
                    "mapping_type": "related",
                    "confidence": 0.55,
                    "rationale": rationale,
                    "source": "manual_research_needed",
                }
            )

    return mappings


def build_status_records(controls: list[dict], timestamp: str) -> list[dict]:
    records = []
    for control in controls:
        code = control["control_code"]
        status = DEFAULT_STATUS
        status_source = "manual"
        if control["framework_id"] == "nist_sp_800_53":
            if code in APPROVED_NIST_CONTROLS:
                status = "Approved"
                status_source = "ai_review" if code in AI_REVIEWED_NIST_CONTROLS else "manual"
            elif code in AI_REVIEWED_NIST_CONTROLS:
                status = "AI Reviewed"
                status_source = "ai_review"
            elif code in IN_PROGRESS_NIST_CONTROLS:
                status = "In Progress"
            elif code in SUBMITTED_NIST_CONTROLS:
                status = "Submitted for Review"
            elif code in REJECTED_NIST_CONTROLS:
                status = "Rejected"
        if status != DEFAULT_STATUS:
            records.append(
                {
                    "id": f"status:{control['id']}",
                    "control_id": control["id"],
                    "organization_id": "demo_org",
                    "status": status,
                    "status_source": status_source,
                    "last_updated": timestamp,
                }
            )
    return records


def build_progress_history(frameworks: list[dict], controls: list[dict], mappings: list[dict], current_date: date) -> list[dict]:
    snapshots = []
    for framework in frameworks:
        framework_id = framework["id"]
        framework_controls = [control for control in controls if control["framework_id"] == framework_id]
        current_score = risk_score_for_controls(framework_controls)
        current_approved = sum(1 for control in framework_controls if control["status"] == "Approved")
        current_ai_reviewed = sum(1 for control in framework_controls if control["status"] == "AI Reviewed")
        for offset_days, label in [(-365, "one_year_ago"), (-90, "three_months_ago"), (0, "now")]:
            multiplier = 1 if offset_days == 0 else (0.82 if offset_days == -90 else 0.64)
            approved = max(0, int(current_approved * multiplier))
            ai_reviewed = max(0, int(current_ai_reviewed * multiplier))
            score = round(max(0, min(100, current_score * multiplier)), 1)
            snapshots.append(
                {
                    "snapshot_date": (current_date + timedelta(days=offset_days)).isoformat(),
                    "label": label,
                    "framework_id": framework_id,
                    "risk_posture_score": score,
                    "approved_controls": approved,
                    "ai_reviewed_controls": ai_reviewed,
                    "pending_controls": max(0, len(framework_controls) - approved - ai_reviewed),
                }
            )
    return snapshots


def build_source_inventory(frameworks: list[dict], controls: list[dict], mappings: list[dict]) -> str:
    controls_by_framework = {framework["id"]: 0 for framework in frameworks}
    for control in controls:
        controls_by_framework[control["framework_id"]] = controls_by_framework.get(control["framework_id"], 0) + 1

    mapping_counts = {}
    for mapping in mappings:
        target = mapping["target_framework_id"]
        mapping_counts[target] = mapping_counts.get(target, 0) + 1

    lines = [
        "# Phase 1 Source Inventory",
        "",
        "## Local framework files",
        "",
        "| Framework | Local file | Controls loaded | Notes |",
        "|---|---|---:|---|",
    ]
    for framework in frameworks:
        framework_id = framework["id"]
        file_ref = framework["source_url"]
        count = controls_by_framework.get(framework_id, 0)
        notes = "Loaded from OSA local copy" if framework_id != "nist_sp_800_53" else "Primary NIST SP 800-53 control library"
        if framework_id in {"nist_ai_rmf", "aiuc1"}:
            notes = "Phase 1 placeholder controls; AI mappings require GRC validation"
        lines.append(f"| {framework['name']} | {file_ref} | {count} | {notes} |")

    lines.extend(
        [
            "",
            "## Mapping files",
            "",
            "| Source | Target framework | Mapping count | Source label |",
            "|---|---|---:|---|",
        ]
    )
    for framework_id in ["nist_csf_2", "pci_dss_v4", "cis_controls_v8", "nist_ai_rmf", "aiuc1"]:
        lines.append(f"| NIST SP 800-53 | {next(f['name'] for f in frameworks if f['id'] == framework_id)} | {mapping_counts.get(framework_id, 0)} | OSA or manual_research_needed |")

    lines.extend(
        [
            "",
            "## Mapping files found",
            "",
            "- `Frameworks/nist-csf-2.json` contains NIST CSF 2.0 clauses with SP 800-53 control arrays.",
            "- `Frameworks/pci-dss-v4.json` contains PCI DSS v4.0.1 requirements with SP 800-53 control arrays.",
            "- `Frameworks/cis-controls-v8.json` contains CIS Controls v8 safeguards with SP 800-53 control arrays.",
            "- `Frameworks/NIST SP 800 53.json` contains the primary NIST SP 800-53 control library.",
            "- AI governance mappings are marked as research preview and should be replaced with verified AIUC-1 or NIST AI RMF crosswalks.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    timestamp = utc_now()
    current_date = today()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    SEED_DIR.mkdir(parents=True, exist_ok=True)

    frameworks = build_frameworks()
    controls = normalize_nist_800_53(load_raw_framework("nist_sp_800_53"), timestamp)
    for framework_id in ["nist_csf_2", "pci_dss_v4", "cis_controls_v8"]:
        raw = load_raw_framework(framework_id)
        if raw:
            controls.extend(normalize_clause_framework(raw, framework_id, timestamp))
    controls.extend(normalize_ai_frameworks(timestamp))
    mappings = build_mappings(
        [control for control in controls if control["framework_id"] == "nist_sp_800_53"],
        controls,
    )
    status_records = build_status_records(controls, timestamp)
    framework_targets = build_framework_targets(frameworks, current_date)
    progress_history = build_progress_history(frameworks, controls, mappings, current_date)

    write_json(PROCESSED_DIR / "frameworks.json", frameworks)
    write_json(PROCESSED_DIR / "controls.json", controls)
    write_json(PROCESSED_DIR / "crosswalk_mappings.json", mappings)
    write_json(PROCESSED_DIR / "control_status.json", status_records)
    write_json(PROCESSED_DIR / "framework_targets.json", framework_targets)
    write_json(PROCESSED_DIR / "progress_history.json", progress_history)
    write_json(SEED_DIR / "status_options.json", {"status_options": STATUS_OPTIONS, "default_status": DEFAULT_STATUS})
    (PROCESSED_DIR.parent / "source_inventory.md").write_text(
        build_source_inventory(frameworks, controls, mappings),
        encoding="utf-8",
    )

    print(f"Frameworks: {len(frameworks)}")
    print(f"Controls: {len(controls)}")
    print(f"Mappings: {len(mappings)}")
    print(f"Status records: {len(status_records)}")


if __name__ == "__main__":
    main()
