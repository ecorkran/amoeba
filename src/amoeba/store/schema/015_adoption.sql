-- Adoption (slice 264, D2, D6). Adds only: it deletes and rebuilds nothing.
--
-- adoption: at most one row, written only by a hub's load of a laptop's store. It
-- holds the SHA-256 of the store that was loaded, when, and the row counts the load
-- answered with (JSON), so a repeat of the same upload is answered without loading.
-- A local store's is always empty.
-- closed_mark.reason: why the store takes no writes. A mark written before this
-- migration is set to 'handed_over', which is what every mark before it meant, so
-- the column is never null in a migrated store.

CREATE TABLE adoption (
    adoption_key  INTEGER PRIMARY KEY CHECK (adoption_key = 1),
    loaded_sha256 TEXT NOT NULL,
    loaded_at     TEXT NOT NULL,
    counts        TEXT NOT NULL
);

ALTER TABLE closed_mark ADD COLUMN reason TEXT
    CHECK (reason IS NULL OR reason IN ('handed_over', 'loading'));

UPDATE closed_mark SET reason = 'handed_over';
