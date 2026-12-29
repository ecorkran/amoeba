-- What the judge looked up for a case (slice 322, D8). Adds only, and changes no row.
--
-- cases.look_ups: a JSON list, in the order they were asked: number, name, arguments,
-- known, fact, answer, cut and seconds. A case from before this has none. It is read
-- only for one case's own record, never for a list.

ALTER TABLE cases ADD COLUMN look_ups TEXT NOT NULL DEFAULT '[]';
