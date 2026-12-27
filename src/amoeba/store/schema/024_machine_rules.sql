-- Each machine's rules report (slice 385, D3, D5). Adds only, and changes no row.
--
-- machine_rules: the document each machine last reported about the rules files Amoeba
-- reads in its checkouts: paths, sizes and dates, never a file's text. One row per
-- machine. reported_at is the store's own clock (the hub's, through the door).
-- machines.rules_claim_id: the claim whose rules may still be stored. The claim on a
-- report sets it with report_claim_id, and only storing the rules clears it, so runs
-- that are stored meanwhile do not turn the rules away.

ALTER TABLE machines ADD COLUMN rules_claim_id TEXT;

CREATE TABLE machine_rules (
    machine_id  INTEGER PRIMARY KEY REFERENCES machines (machine_id),
    owner_id    INTEGER REFERENCES owners (owner_id),
    reported_at TEXT NOT NULL,
    document    TEXT NOT NULL
);

CREATE TRIGGER machine_rules_owner_required BEFORE INSERT ON machine_rules
WHEN NEW.owner_id IS NULL
BEGIN
    SELECT RAISE(ABORT, 'machine_rules: owner_id is required; the store has no acting machine');
END;
