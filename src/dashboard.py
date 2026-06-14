from collections import Counter, defaultdict

import streamlit as st

from src.config import STATUS_OPTIONS
from src.crosswalk import projected_status_for_mapping
from src.data_loader import (
    calculate_framework_certification,
    calculate_framework_compliance,
    calculate_overall_compliance,
    calculate_overall_risk_posture,
    controls_by_id,
    framework_name_by_id,
    get_ai_reviewed_control_ids,
    get_controls_by_framework,
    get_mappings_for_control,
    get_mappings_for_target_control,
    get_progress_points,
    get_reviews_for_control,
    load_control_reviews,
    review_count_by_control,
    risk_tier,
    save_control_review,
    save_uploaded_review_file,
    set_control_status,
)


def category_label(category: str) -> str:
    return "AI Governance" if category == "ai_governance" else "Security Frameworks"


def format_days(days: int | None) -> str:
    if days is None:
        return "Not set"
    if days < 0:
        return f"{abs(days)} days overdue"
    if days == 0:
        return "Due today"
    return f"{days} days remaining"


def aggregate_progress_point(progress_history: list[dict], label: str) -> dict:
    points = [item for item in progress_history if item.get("label") == label]
    if not points:
        return {"risk_posture_score": 0, "approved_controls": 0, "pending_controls": 0, "snapshot_date": ""}
    return {
        "snapshot_date": points[0].get("snapshot_date", ""),
        "risk_posture_score": round(sum(item.get("risk_posture_score", 0) for item in points) / len(points), 1),
        "approved_controls": sum(item.get("approved_controls", 0) for item in points),
        "pending_controls": sum(item.get("pending_controls", 0) for item in points),
    }


def show_executive_dashboard(
    frameworks: list[dict],
    controls: list[dict],
    mappings: list[dict],
    progress_history: list[dict],
) -> None:
    st.header("Executive Dashboard")
    st.caption("Normalized scoring is shown as risk posture where 100 means lowest risk. Compliance metrics remain audit-oriented.")

    status_records = None
    overall_compliance = calculate_overall_compliance(controls, status_records)
    overall_risk = calculate_overall_risk_posture(controls)
    one_year = aggregate_progress_point(progress_history, "one_year_ago")
    three_months = aggregate_progress_point(progress_history, "three_months_ago")
    now = aggregate_progress_point(progress_history, "now")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Overall risk posture", f"{overall_risk['score']}/100", overall_risk["tier"])
    col2.metric("Total controls", overall_compliance["total"])
    col3.metric("Approved controls", overall_compliance["approved"])
    col4.metric("AI reviewed controls", overall_compliance["ai_reviewed"])

    st.subheader("Normalized risk posture trend")
    trend_cols = st.columns(3)
    trend_cols[0].metric("1 year ago", f"{one_year['risk_posture_score']}/100", f"Approved: {one_year['approved_controls']}")
    trend_cols[1].metric("3 months ago", f"{three_months['risk_posture_score']}/100", f"Approved: {three_months['approved_controls']}")
    trend_cols[2].metric("Now", f"{now['risk_posture_score']}/100", f"Approved: {now['approved_controls']}")

    st.subheader("Security Frameworks")
    security_frameworks = [framework for framework in frameworks if framework["category"] == "cybersecurity"]
    show_framework_cards(security_frameworks, controls, mappings)

    st.subheader("AI Governance")
    ai_frameworks = [framework for framework in frameworks if framework["category"] == "ai_governance"]
    show_framework_cards(ai_frameworks, controls, mappings)

    st.subheader("All-framework compliance table")
    rows = []
    for framework in frameworks:
        certification = calculate_framework_certification(framework["id"], controls, mappings)
        rows.append(
            {
                "Framework": framework["name"],
                "Category": category_label(framework["category"]),
                "Risk posture": f"{certification['risk_posture_score']}/100",
                "Risk tier": certification["risk_tier"],
                "Certification readiness": f"{certification['certification_readiness_pct']}%",
                "Time remaining": format_days(certification["days_remaining"]),
                "Approved": certification["approved"],
                "Pending": certification["pending"],
                "AI reviewed": certification["ai_reviewed"],
            }
        )
    st.dataframe(rows, use_container_width=True, hide_index=True)


def show_framework_cards(frameworks: list[dict], controls: list[dict], mappings: list[dict]) -> None:
    if not frameworks:
        st.info("No frameworks in this section.")
        return
    cols = st.columns(min(len(frameworks), 3))
    for index, framework in enumerate(frameworks):
        certification = calculate_framework_certification(framework["id"], controls, mappings)
        with cols[index % len(cols)]:
            st.markdown(f"**{framework['name']}**")
            st.caption(framework["version"])
            st.progress(certification["risk_posture_score"] / 100)
            st.metric("Risk posture", f"{certification['risk_posture_score']}/100", certification["risk_tier"])
            st.metric("Readiness", f"{certification['certification_readiness_pct']}%")
            st.caption(f"Target: {certification['target_certification_date']} | {format_days(certification['days_remaining'])}")


def show_framework_dashboard(
    frameworks: list[dict],
    controls: list[dict],
    mappings: list[dict],
    progress_history: list[dict],
) -> None:
    st.header("Framework Dashboard")
    st.caption("Select a framework here to view certification readiness, audit control status, AI review status, and time remaining.")

    framework_lookup = {framework["id"]: framework for framework in frameworks}
    selected_framework_id = st.session_state.get("selected_framework_id", "nist_sp_800_53")
    selected_framework_id = st.selectbox(
        "Framework",
        options=[framework["id"] for framework in frameworks],
        format_func=lambda value: framework_lookup[value]["name"],
        index=[framework["id"] for framework in frameworks].index(selected_framework_id)
        if selected_framework_id in framework_lookup
        else 0,
    )
    st.session_state.selected_framework_id = selected_framework_id
    selected_framework = framework_lookup[selected_framework_id]
    framework_controls = get_controls_by_framework(selected_framework_id)
    certification = calculate_framework_certification(selected_framework_id, controls, mappings)
    points = get_progress_points(selected_framework_id, progress_history)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Certification readiness", f"{certification['certification_readiness_pct']}%", risk_tier(certification["risk_posture_score"]))
    col2.metric("Time remaining", format_days(certification["days_remaining"]), selected_framework["version"])
    col3.metric("Risk posture", f"{certification['risk_posture_score']}/100", certification["risk_tier"])
    col4.metric("Target date", certification["target_certification_date"] or "Not set")

    st.subheader("Certification control metrics")
    metric_cols = st.columns(5)
    metric_cols[0].metric("Total controls", certification["total"])
    metric_cols[1].metric("Approved", certification["approved"])
    metric_cols[2].metric("Pending", certification["pending"])
    metric_cols[3].metric("AI reviewed", certification["ai_reviewed"])
    metric_cols[4].metric("Rejected", certification["rejected"])

    st.subheader("Progress tracking")
    trend_cols = st.columns(3)
    trend_cols[0].metric("1 year ago", f"{points.get('one_year_ago', {}).get('risk_posture_score', 0)}/100", f"Approved: {points.get('one_year_ago', {}).get('approved_controls', 0)}")
    trend_cols[1].metric("3 months ago", f"{points.get('three_months_ago', {}).get('risk_posture_score', 0)}/100", f"Approved: {points.get('three_months_ago', {}).get('approved_controls', 0)}")
    trend_cols[2].metric("Now", f"{points.get('now', {}).get('risk_posture_score', 0)}/100", f"Approved: {points.get('now', {}).get('approved_controls', 0)}")

    st.subheader("Control status breakdown")
    status_counts = Counter(control["status"] for control in framework_controls)
    st.bar_chart({status: status_counts.get(status, 0) for status in STATUS_OPTIONS})

    st.subheader("Audit control table")
    status_filter = st.selectbox("Filter by status", options=["All"] + STATUS_OPTIONS)
    filtered_controls = framework_controls if status_filter == "All" else [control for control in framework_controls if control["status"] == status_filter]
    st.dataframe(
        [
            {
                "Control": control["control_code"],
                "Title": control["title"],
                "Family": control["family"],
                "Status": control["status"],
                "Level": control["level"],
            }
            for control in filtered_controls
        ],
        use_container_width=True,
        hide_index=True,
    )

    control_lookup = controls_by_id(controls)
    selected_control_id = st.selectbox(
        "Control detail",
        options=[control["id"] for control in framework_controls],
        format_func=lambda value: f"{control_lookup[value]['control_code']} - {control_lookup[value]['title']}",
    )
    selected_control = control_lookup[selected_control_id]
    show_control_detail(selected_control, selected_framework)


def show_control_detail(selected_control: dict, selected_framework: dict) -> None:
    st.subheader(f"{selected_control['control_code']} - {selected_control['title']}")
    st.write(f"Framework: {selected_framework['name']}")
    st.write(f"Family: {selected_control['family']}")
    st.write(f"Level: {selected_control['level']}")
    st.write(f"Status: {selected_control['status']}")
    st.write("Description")
    st.write(selected_control["description"])


def show_review_form(selected_control: dict) -> None:
    st.subheader("Review and update status")
    reviews = get_reviews_for_control(selected_control["id"])
    review_counts = review_count_by_control()

    col1, col2 = st.columns(2)
    reviewer_name = col1.text_input("Reviewer name", value="GRC Reviewer")
    new_status = col2.selectbox(
        "New control status",
        options=list(STATUS_OPTIONS),
        index=list(STATUS_OPTIONS).index(selected_control["status"]) if selected_control["status"] in STATUS_OPTIONS else 0,
    )
    comment = st.text_area("Share review comment", placeholder="Summarize evidence, gaps, exceptions, or approval rationale.")
    uploaded_files = st.file_uploader("Upload supporting evidence", accept_multiple_files=True)

    if st.button("Submit review and update status"):
        if not comment.strip() and not uploaded_files:
            st.warning("Add a review comment or upload supporting evidence before submitting.")
            return
        saved_files = []
        for uploaded_file in uploaded_files:
            saved_files.append(save_uploaded_review_file(selected_control["id"], uploaded_file))
        save_control_review(
            control_id=selected_control["id"],
            reviewer_name=reviewer_name,
            comment=comment.strip(),
            uploaded_files=saved_files,
            status=new_status,
            status_source="ai_review" if new_status == "AI Reviewed" else "manual",
        )
        set_control_status(selected_control["id"], new_status, status_source="ai_review" if new_status == "AI Reviewed" else "manual")
        st.success(f"Reviewed {selected_control['control_code']} and updated status to {new_status}.")
        st.rerun()

    if reviews:
        st.subheader("Review history")
        for review in sorted(reviews, key=lambda item: item.get("created_at", ""), reverse=True):
            with st.expander(f"{review.get('created_at', '')} - {review.get('reviewer_name', 'Reviewer')} - {review.get('status', '')}", expanded=False):
                st.write(review.get("comment", ""))
                if review.get("uploaded_files"):
                    st.write("Uploaded files:")
                    for file_info in review["uploaded_files"]:
                        st.write(f"- {file_info['name']} ({file_info['size']} bytes)")
                st.caption(f"Reviews for this control: {review_counts.get(selected_control['id'], 0)}")
    else:
        st.caption(f"Reviews for this control: {review_counts.get(selected_control['id'], 0)}")


def show_review_controls(frameworks: list[dict], controls: list[dict], mappings: list[dict]) -> None:
    st.header("Review Control")
    st.caption("Review audit controls, share comments, upload evidence, and update control status from this page only.")

    framework_lookup = framework_name_by_id(frameworks)
    selected_framework_id = st.session_state.get("selected_framework_id", "nist_sp_800_53")
    selected_framework_id = st.selectbox(
        "Framework",
        options=[framework["id"] for framework in frameworks],
        format_func=lambda value: framework_lookup[value],
        index=[framework["id"] for framework in frameworks].index(selected_framework_id)
        if selected_framework_id in framework_lookup
        else 0,
    )
    st.session_state.selected_framework_id = selected_framework_id

    framework_controls = get_controls_by_framework(selected_framework_id)
    control_lookup = {control["id"]: control for control in framework_controls}
    review_counts = review_count_by_control()

    col_a, col_b, col_c, col_d = st.columns(4)
    col_a.metric("Controls in framework", len(framework_controls))
    col_b.metric("Pending review", sum(1 for control in framework_controls if control["status"] in {"Not Started", "Rejected"}))
    col_c.metric("AI reviewed", sum(1 for control in framework_controls if control["status"] == "AI Reviewed"))
    col_d.metric("Approved", sum(1 for control in framework_controls if control["status"] == "Approved"))

    family_options = sorted({control["family"] for control in framework_controls})
    status_options = ["All"] + list(STATUS_OPTIONS)
    col1, col2, col3 = st.columns([1, 1, 2])
    selected_family = col1.selectbox("Family / category", options=["All"] + family_options)
    selected_status = col2.selectbox("Review status", options=status_options)
    search = col3.text_input("Search control code, title, or description", "")

    filtered_controls = []
    for control in framework_controls:
        haystack = f"{control['control_code']} {control['title']} {control['family']} {control['description']}".lower()
        family_match = selected_family == "All" or control["family"] == selected_family
        status_match = selected_status == "All" or control["status"] == selected_status
        search_match = not search or search.lower() in haystack
        if family_match and status_match and search_match:
            control = dict(control)
            control["Reviews"] = review_counts.get(control["id"], 0)
            filtered_controls.append(control)

    left, right = st.columns([1.15, 1.85])
    with left:
        st.subheader("Controls awaiting review")
        st.dataframe(
            [
                {
                    "Control code": control["control_code"],
                    "Title": control["title"],
                    "Family / category": control["family"],
                    "Status": control["status"],
                    "Reviews": control["Reviews"],
                }
                for control in filtered_controls
            ],
            use_container_width=True,
            hide_index=True,
        )

    with right:
        if not filtered_controls:
            st.info("No controls match the current filters.")
            return
        selected_control_id = st.selectbox(
            "Select control to review",
            options=[control["id"] for control in filtered_controls],
            format_func=lambda value: f"{control_lookup[value]['control_code']} - {control_lookup[value]['title']}",
        )
        selected_control = control_lookup[selected_control_id]
        show_control_detail(selected_control, {"name": framework_lookup[selected_framework_id]})
        show_review_form(selected_control)


def show_framework_mapper(frameworks: list[dict], controls: list[dict], mappings: list[dict]) -> None:
    st.header("Framework Mapper")
    st.caption("Map any selected framework control to NIST SP 800-53, then expand through NIST to related controls in other frameworks.")

    framework_lookup = framework_name_by_id(frameworks)
    control_lookup = controls_by_id(controls)
    selected_framework_id = st.selectbox(
        "Source framework",
        options=[framework["id"] for framework in frameworks],
        format_func=lambda value: framework_lookup[value],
        index=[framework["id"] for framework in frameworks].index("nist_sp_800_53") if "nist_sp_800_53" in framework_lookup else 0,
    )
    source_controls = [control for control in controls if control["framework_id"] == selected_framework_id]
    selected_control_id = st.selectbox(
        "Source control",
        options=[control["id"] for control in source_controls],
        format_func=lambda value: f"{control_lookup[value]['control_code']} - {control_lookup[value]['title']}",
    )
    selected_control = control_lookup[selected_control_id]

    st.subheader(f"{selected_control['control_code']} - {selected_control['title']}")
    st.write(f"Framework: {framework_lookup[selected_framework_id]}")
    st.write(f"Family: {selected_control['family']}")
    st.write(f"Status: {selected_control['status']}")
    st.write(selected_control["description"])

    if selected_framework_id == "nist_sp_800_53":
        nist_anchors = [selected_control_id]
        reverse_mappings = []
    else:
        reverse_mappings = get_mappings_for_target_control(selected_control_id)
        nist_anchors = [mapping["source_control_id"] for mapping in reverse_mappings]

    if not nist_anchors:
        st.warning("No NIST SP 800-53 anchor mapping was found for this control.")
        return

    st.subheader("NIST SP 800-53 anchor controls")
    anchor_rows = []
    for anchor_id in nist_anchors:
        anchor = control_lookup[anchor_id]
        anchor_rows.append(
            {
                "NIST control": f"{anchor['control_code']} - {anchor['title']}",
                "NIST status": anchor["status"],
                "Projected target status": projected_status_for_mapping(anchor["status"], "equivalent"),
            }
        )
    st.dataframe(anchor_rows, use_container_width=True, hide_index=True)

    if reverse_mappings:
        st.subheader("Reverse mapping to NIST SP 800-53")
        st.dataframe(
            [
                {
                    "Source framework": framework_lookup[mapping["target_framework_id"]],
                    "Source control": f"{selected_control['control_code']} - {selected_control['title']}",
                    "NIST control": f"{control_lookup[mapping['source_control_id']]['control_code']} - {control_lookup[mapping['source_control_id']]['title']}",
                    "Mapping type": mapping["mapping_type"],
                    "Confidence": f"{mapping['confidence']:.2f}",
                    "Source": mapping["source"],
                }
                for mapping in reverse_mappings
            ],
            use_container_width=True,
            hide_index=True,
        )

    expanded = []
    seen = set()
    for anchor_id in nist_anchors:
        for mapping in get_mappings_for_control(anchor_id):
            key = (mapping["target_framework_id"], mapping["target_control_id"], mapping["source_control_id"])
            if key in seen:
                continue
            seen.add(key)
            target_control = control_lookup.get(mapping["target_control_id"], {})
            anchor_control = control_lookup[mapping["source_control_id"]]
            expanded.append(
                {
                    "Target framework": framework_lookup.get(mapping["target_framework_id"], mapping["target_framework_id"]),
                    "Target control": f"{target_control.get('control_code', mapping['target_control_id'])} - {target_control.get('title', '')}",
                    "Via NIST": f"{anchor_control['control_code']} - {anchor_control['title']}",
                    "Mapping type": mapping["mapping_type"],
                    "Confidence": f"{mapping['confidence']:.2f}",
                    "Projected status": projected_status_for_mapping(anchor_control["status"], mapping["mapping_type"]),
                    "Source": mapping["source"],
                    "Rationale": mapping["rationale"],
                }
            )

    st.subheader("Inter-framework expansion")
    if not expanded:
        st.info("No expanded mappings are available from the selected NIST anchor.")
        return

    grouped = defaultdict(list)
    for item in expanded:
        grouped[item["Target framework"]].append(item)
    for target_framework, rows in sorted(grouped.items()):
        with st.expander(target_framework, expanded=True):
            st.dataframe(rows, use_container_width=True, hide_index=True)
