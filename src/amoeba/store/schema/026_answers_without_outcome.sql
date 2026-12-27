-- The index that finds the answers still to be delivered to their runs. This migration
-- changes no row.
--
-- The hub asks for them on every call of a machine. Almost every stored answer has its
-- outcome, so this holds a few rows however many answers there are. store/
-- sql_local_work.py names it with INDEXED BY, so a later migration that rebuilds the
-- table must make it again.

CREATE INDEX answers_without_outcome ON answers (seq) WHERE resume_outcome IS NULL;
