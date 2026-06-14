CREATE TABLE IF NOT EXISTS frameworks (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    version TEXT,
    category TEXT NOT NULL,
    source TEXT,
    source_url TEXT
);

CREATE TABLE IF NOT EXISTS controls (
    id TEXT PRIMARY KEY,
    framework_id TEXT NOT NULL REFERENCES frameworks(id),
    control_code TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    family TEXT,
    level TEXT,
    status TEXT DEFAULT 'Not Started',
    owner TEXT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_controls_framework_id ON controls(framework_id);
CREATE INDEX IF NOT EXISTS idx_controls_status ON controls(status);

CREATE TABLE IF NOT EXISTS crosswalk_mappings (
    id TEXT PRIMARY KEY,
    source_framework_id TEXT NOT NULL REFERENCES frameworks(id),
    source_control_id TEXT NOT NULL REFERENCES controls(id),
    target_framework_id TEXT NOT NULL REFERENCES frameworks(id),
    target_control_id TEXT NOT NULL REFERENCES controls(id),
    mapping_type TEXT CHECK (mapping_type IN ('equivalent', 'partial', 'related', 'inherited')),
    confidence NUMERIC(3, 2) DEFAULT 1.0,
    rationale TEXT,
    source TEXT
);

CREATE INDEX IF NOT EXISTS idx_crosswalk_source_control ON crosswalk_mappings(source_control_id);
CREATE INDEX IF NOT EXISTS idx_crosswalk_target_framework ON crosswalk_mappings(target_framework_id);

CREATE TABLE IF NOT EXISTS control_status (
    id TEXT PRIMARY KEY,
    control_id TEXT NOT NULL REFERENCES controls(id),
    organization_id TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN (
        'Not Started',
        'In Progress',
        'Submitted for Review',
        'AI Reviewed',
        'Approved',
        'Rejected',
        'Satisfied by Crosswalk',
        'Partially Satisfied by Crosswalk',
        'Related Evidence Available'
    )),
    status_source TEXT,
    last_updated TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_control_status_control_id ON control_status(control_id);
CREATE INDEX IF NOT EXISTS idx_control_status_organization_id ON control_status(organization_id);

CREATE TABLE IF NOT EXISTS framework_targets (
    framework_id TEXT PRIMARY KEY REFERENCES frameworks(id),
    target_certification_date DATE,
    target_days INTEGER
);

CREATE TABLE IF NOT EXISTS progress_history (
    id TEXT PRIMARY KEY,
    snapshot_date DATE NOT NULL,
    label TEXT NOT NULL,
    framework_id TEXT NOT NULL REFERENCES frameworks(id),
    risk_posture_score NUMERIC(5, 2),
    approved_controls INTEGER,
    ai_reviewed_controls INTEGER,
    pending_controls INTEGER
);

CREATE INDEX IF NOT EXISTS idx_progress_history_framework_id ON progress_history(framework_id);
CREATE INDEX IF NOT EXISTS idx_progress_history_label ON progress_history(label);

CREATE TABLE IF NOT EXISTS control_reviews (
    id TEXT PRIMARY KEY,
    control_id TEXT NOT NULL REFERENCES controls(id),
    organization_id TEXT NOT NULL,
    reviewer_name TEXT,
    comment TEXT,
    uploaded_files JSONB,
    status TEXT NOT NULL,
    status_source TEXT,
    created_at TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_control_reviews_control_id ON control_reviews(control_id);
CREATE INDEX IF NOT EXISTS idx_control_reviews_created_at ON control_reviews(created_at);


