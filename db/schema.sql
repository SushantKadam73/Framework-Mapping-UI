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
    status TEXT NOT NULL,
    status_source TEXT,
    last_updated TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_control_status_control_id ON control_status(control_id);
CREATE INDEX IF NOT EXISTS idx_control_status_organization_id ON control_status(organization_id);
