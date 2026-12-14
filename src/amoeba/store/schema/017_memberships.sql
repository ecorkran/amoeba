-- Members in several programs (slice 267, D1, D2, D9). Times are UTC ISO-8601 text.
--
-- memberships: one row per member and program, a removed member's included. It
-- replaces members.program_id. Whether a membership is active is the member's
-- removed_at, so the table has no state of its own.
--
-- dependency_pairs and members are rebuilt: the old column is in members'
-- UNIQUE (program_id, project_id) and is a foreign key target, so SQLite cannot drop
-- it, and the pairs' foreign keys point at it. A pair is now keyed by its program as
-- well, so two repos that share two programs can hold it in each. Rows are only
-- copied: none is changed or dropped.

CREATE TABLE memberships (
    member_id  TEXT NOT NULL REFERENCES members (project_id),
    program_id TEXT NOT NULL REFERENCES programs (program_id),
    added_at   TEXT NOT NULL,
    owner_id   INTEGER REFERENCES owners (owner_id),
    PRIMARY KEY (member_id, program_id)
);

CREATE UNIQUE INDEX memberships_by_program ON memberships (program_id, member_id);

CREATE TRIGGER memberships_owner_required BEFORE INSERT ON memberships
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'memberships: owner_id is required; the store has no acting machine');
END;

INSERT INTO memberships (member_id, program_id, added_at, owner_id)
SELECT project_id, program_id, registered_at, owner_id FROM members;

CREATE TABLE dependency_pairs_new (
    program_id    TEXT NOT NULL,
    provider_id   TEXT NOT NULL,
    consumer_id   TEXT NOT NULL,
    consumed      TEXT NOT NULL CHECK (consumed IN ('from_source', 'from_release')),
    registered_at TEXT NOT NULL,
    updated_at    TEXT NOT NULL,
    owner_id      INTEGER REFERENCES owners (owner_id),
    PRIMARY KEY (program_id, provider_id, consumer_id),
    FOREIGN KEY (program_id, provider_id) REFERENCES memberships (program_id, member_id),
    FOREIGN KEY (program_id, consumer_id) REFERENCES memberships (program_id, member_id),
    CHECK (provider_id <> consumer_id)
);

INSERT INTO dependency_pairs_new (program_id, provider_id, consumer_id, consumed,
    registered_at, updated_at, owner_id)
SELECT program_id, provider_id, consumer_id, consumed, registered_at, updated_at,
    owner_id
FROM dependency_pairs;

DROP TABLE dependency_pairs;

ALTER TABLE dependency_pairs_new RENAME TO dependency_pairs;

CREATE TRIGGER dependency_pairs_owner_required BEFORE INSERT ON dependency_pairs
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'dependency_pairs: owner_id is required; the store has no acting machine');
END;

CREATE TABLE members_new (
    project_id      TEXT PRIMARY KEY,
    rules_paths     TEXT NOT NULL,
    authorize_allow TEXT NOT NULL,
    authorize_deny  TEXT NOT NULL,
    registered_at   TEXT NOT NULL,
    updated_at      TEXT NOT NULL,
    removed_at      TEXT,
    rules_from      TEXT NOT NULL DEFAULT 'named'
                    CHECK (rules_from IN ('named', 'config_default')),
    wake_command    TEXT,
    owner_id        INTEGER REFERENCES owners (owner_id),
    name            TEXT COLLATE NOCASE,
    origin          TEXT
);

-- Copied before the name trigger exists: a member from before 012 may have no name.
INSERT INTO members_new (project_id, rules_paths, authorize_allow, authorize_deny,
    registered_at, updated_at, removed_at, rules_from, wake_command, owner_id, name,
    origin)
SELECT project_id, rules_paths, authorize_allow, authorize_deny, registered_at,
    updated_at, removed_at, rules_from, wake_command, owner_id, name, origin
FROM members;

DROP TABLE members;

ALTER TABLE members_new RENAME TO members;

CREATE UNIQUE INDEX members_active_name ON members (name) WHERE removed_at IS NULL;

CREATE UNIQUE INDEX members_active_origin ON members (origin) WHERE removed_at IS NULL;

CREATE TRIGGER members_name_required BEFORE INSERT ON members
WHEN NEW.name IS NULL
BEGIN
    SELECT RAISE(ABORT, 'members: name is required; a member is made with a name');
END;

CREATE TRIGGER members_owner_required BEFORE INSERT ON members
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'members: owner_id is required; the store has no acting machine');
END;
