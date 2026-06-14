CROSSWALK_ADJUSTED_STATUSES = {
    "Satisfied by Crosswalk",
    "Partially Satisfied by Crosswalk",
    "Related Evidence Available",
}


def projected_status_for_mapping(source_status: str, mapping_type: str) -> str:
    if source_status == "AI Reviewed":
        return "AI reviewed; approval pending"
    if source_status != "Approved":
        return "Pending source approval"
    if mapping_type == "equivalent":
        return "Satisfied by NIST SP 800-53 evidence"
    if mapping_type == "partial":
        return "Partially Satisfied by Crosswalk"
    if mapping_type == "related":
        return "Related Evidence Available"
    if mapping_type == "inherited":
        return "Satisfied by Crosswalk"
    return "Pending source approval"


def is_crosswalk_adjusted(status: str) -> bool:
    return status in CROSSWALK_ADJUSTED_STATUSES


def coverage_to_mapping_type(coverage_pct: int | float) -> str:
    if coverage_pct >= 85:
        return "equivalent"
    if coverage_pct >= 40:
        return "partial"
    return "related"
