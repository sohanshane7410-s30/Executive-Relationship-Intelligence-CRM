
CREATE TABLE IF NOT EXISTS organizations (
    organization_id INTEGER PRIMARY KEY AUTOINCREMENT,
    organization_name TEXT NOT NULL,
    industry TEXT,
    headquarters TEXT,
    website TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS executives (
    executive_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    current_title TEXT,
    organization_id INTEGER,
    location TEXT,
    years_experience INTEGER,
    professional_summary TEXT,
    linkedin_url TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (organization_id)
        REFERENCES organizations(organization_id)
);

CREATE TABLE IF NOT EXISTS interactions (
    interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    executive_id INTEGER NOT NULL,
    interaction_type TEXT NOT NULL,
    interaction_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    next_followup_date DATE,
    FOREIGN KEY (executive_id)
        REFERENCES executives(executive_id)
);

CREATE TABLE IF NOT EXISTS relationships (
    relationship_id INTEGER PRIMARY KEY AUTOINCREMENT,
    executive_id INTEGER NOT NULL UNIQUE,
    relationship_strength INTEGER DEFAULT 0,
    relationship_status TEXT DEFAULT 'New',
    last_contact_date DATE,
    researcher_notes TEXT,
    FOREIGN KEY (executive_id)
        REFERENCES executives(executive_id)
);

CREATE TABLE IF NOT EXISTS opportunities (
    opportunity_id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_title TEXT NOT NULL,
    organization_id INTEGER,
    industry TEXT,
    seniority_level TEXT,
    role_description TEXT,
    status TEXT DEFAULT 'Open',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (organization_id)
        REFERENCES organizations(organization_id)
);

CREATE TABLE IF NOT EXISTS executive_opportunities (
    executive_id INTEGER NOT NULL,
    opportunity_id INTEGER NOT NULL,
    match_score REAL DEFAULT 0,
    match_status TEXT DEFAULT 'Under Review',
    PRIMARY KEY (executive_id, opportunity_id),
    FOREIGN KEY (executive_id)
        REFERENCES executives(executive_id),
    FOREIGN KEY (opportunity_id)
        REFERENCES opportunities(opportunity_id)
);

