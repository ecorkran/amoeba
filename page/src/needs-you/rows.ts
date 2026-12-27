import { pauseKey, type AskedQuestion, type Draft } from "../answer/drafts";
import { NeedsYouKind } from "../data/constants";
import type { NeedsYouEntry } from "../data/needs-you-schemas";

/** One row of the list: an entry, or a question that is no longer one but whose draft is kept. */
export type Row =
  | { key: string; entry: NeedsYouEntry; asked: AskedQuestion | null }
  | { key: string; entry: null; asked: AskedQuestion };

/** The question of an entry that a sentence clears; `null` for the other kinds. */
function askedOf(entry: NeedsYouEntry): AskedQuestion | null {
  switch (entry.kind) {
    case NeedsYouKind.Question:
    case NeedsYouKind.RefusedResume: {
      const { run, kind, since, text } = entry;
      return { runId: run.run_id, pausedAt: run.paused_at, kind, since, text };
    }
    case NeedsYouKind.Session:
    case NeedsYouKind.UndeliveredMessage:
    case NeedsYouKind.PausedRun:
      return null;
  }
}

/** What names an entry that no sentence clears, from one read to the next. */
function keyOf(entry: NeedsYouEntry): string {
  if (entry.kind === NeedsYouKind.Session) return entry.session.session_id;
  if (entry.kind === NeedsYouKind.UndeliveredMessage) return entry.message.id;
  return JSON.stringify([entry.kind, entry.run.run_id, entry.run.paused_at]);
}

function rowOf(entry: NeedsYouEntry): Row {
  const asked = askedOf(entry);
  return { key: asked === null ? keyOf(entry) : pauseKey(asked), entry, asked };
}

const KIND_ORDER: readonly NeedsYouKind[] = Object.values(NeedsYouKind);

type Placed = Pick<AskedQuestion, "since"> & { kind: NeedsYouKind };

/** Whether `one` stands before `other` in the hub's order: by kind, then oldest first. */
function isBefore(one: Placed, other: Placed): boolean {
  const kinds = KIND_ORDER.indexOf(one.kind) - KIND_ORDER.indexOf(other.kind);
  if (kinds !== 0) return kinds < 0;
  return (one.since?.getTime() ?? 0) < (other.since?.getTime() ?? 0);
}

/**
 * The entries in the hub's order, and where it stood each question that has gone but whose
 * draft is `kept`: so a form the user is typing in does not move when its entry goes.
 */
export function rowsOf(entries: readonly NeedsYouEntry[], kept: readonly (readonly [string, Draft])[]): Row[] {
  const rows = entries.map(rowOf);
  const listed = new Set(rows.map(({ key }) => key));
  for (const [key, { question }] of kept) {
    if (listed.has(key)) continue;
    const after = rows.findIndex(({ entry, asked }) => {
      const placed = entry ?? asked;
      return isBefore(question, placed);
    });
    rows.splice(after === -1 ? rows.length : after, 0, { key, entry: null, asked: question });
  }
  return rows;
}
