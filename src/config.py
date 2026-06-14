from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
SEED_DATA_DIR = DATA_DIR / "seed"
FRAMEWORKS_DIR = PROJECT_ROOT / "Frameworks"

FRAMEWORKS_FILE = PROCESSED_DATA_DIR / "frameworks.json"
CONTROLS_FILE = PROCESSED_DATA_DIR / "controls.json"
CROSSWALK_MAPPINGS_FILE = PROCESSED_DATA_DIR / "crosswalk_mappings.json"
CONTROL_STATUS_FILE = PROCESSED_DATA_DIR / "control_status.json"
FRAMEWORK_TARGETS_FILE = PROCESSED_DATA_DIR / "framework_targets.json"
PROGRESS_HISTORY_FILE = PROCESSED_DATA_DIR / "progress_history.json"
CONTROL_REVIEWS_FILE = PROCESSED_DATA_DIR / "control_reviews.json"
UPLOADS_DIR = DATA_DIR / "uploads"

DEFAULT_ORGANIZATION_ID = "demo_org"
DEFAULT_STATUS = "Not Started"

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
