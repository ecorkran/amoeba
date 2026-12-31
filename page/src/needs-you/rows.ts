import { questionKey, type AskedQuestion, type Draft } from "../answer/drafts";
import { NeedsYouKind, NeedsYouPart, Stalls } from "../data/constants";
import type { NeedsYouEntry } from "../data/needs-you-schemas";
import { Purpose, type ResendPlace } from "../message/message-drafts";

/**
 * One row of the list: an entry, or a question or an undelivered message that is no longer one
 * but whose draft is kept. `asked` and `resend` are what the row's form is about.
 */
export type Row =
  | { key: string; entry: NeedsYouEntry; asked: AskedQuestion | null; resend: ResendPlace | null }
  | { key: string; entry: null; asked: AskedQuestion; resend: null }
  | { key: string; entry: null; asked: null; resend: ResendPlace };

/** The question of an entry that a sentence clears; `null` for the other kinds. */
function askedOf(entry: NeedsYouEntry): AskedQuestion | null {
  switch (entry.kind) {
    case NeedsYouKind.Question:
    case NeedsYouKind.RefusedResume: {
      const { run, kind, part, stalls, since, text } = entry;
      const subject = { kind: "pause", runId: run.run_id, pausedAt: run.paused_at } as const;
      return { subject, kind, part, stalls, since, text, held: null };
    }
    case NeedsYouKind.Case: {
      const { case: held, kind, part, stalls, since, text } = entry;
      const recommendation = held.can_take ? held.recommendation : null;
      const subject = { kind: "case", number: held.case } as const;
      return { subject, kind, part, stalls, since, text, held: { recommendation, writing: held.writing, mandate: held.mandate } };
    }
    case NeedsYouKind.Session:
    case NeedsYouKind.UndeliveredMessage:
    case NeedsYouKind.PausedRun:
      return null;
  }
}

/** The message of an entry that can be sent again; `null` for the other kinds. */
function resendOf(entry: NeedsYouEntry): ResendPlace | null {
  if (entry.kind !== NeedsYouKind.UndeliveredMessage) return null;
  const { message, part, stalls, since } = entry;
  return { purpose: Purpose.Resend, id: message.id, member: message.member.name, part, stalls, since };
}

/** What names an entry that no sentence clears, from one read to the next. */
function keyOf(entry: NeedsYouEntry): string {
  if (entry.kind === NeedsYouKind.Case) return `case:${entry.case.case}`;
  if (entry.kind === NeedsYouKind.Session) return entry.session.session_id;
  if (entry.kind === NeedsYouKind.UndeliveredMessage) return entry.message.id;
  return JSON.stringify([entry.kind, entry.run.run_id, entry.run.paused_at]);
}

function rowOf(entry: NeedsYouEntry): Row {
  const asked = askedOf(entry);
  return { key: asked === null ? keyOf(entry) : questionKey(asked), entry, asked, resend: resendOf(entry) };
}

const PART_ORDER: readonly NeedsYouPart[] = Object.values(NeedsYouPart);
const STALLS_ORDER: readonly Stalls[] = Object.values(Stalls);

interface Placed {
  part: NeedsYouPart;
  stalls: Stalls;
  since: Date | null;
}

/** Where a row stands in the hub's order, whether or not it is still an entry. */
function placeOf({ entry, asked, resend }: Row): Placed {
  return entry ?? asked ?? resend;
}

/** Whether `one` stands before `other` in the hub's order: by part, by what they stall, then oldest first. */
function isBefore(one: Placed, other: Placed): boolean {
  const parts = PART_ORDER.indexOf(one.part) - PART_ORDER.indexOf(other.part);
  if (parts !== 0) return parts < 0;
  const stalls = STALLS_ORDER.indexOf(one.stalls) - STALLS_ORDER.indexOf(other.stalls);
  if (stalls !== 0) return stalls < 0;
  return (one.since?.getTime() ?? Infinity) < (other.since?.getTime() ?? Infinity);
}

/** The rows of each part that has one, in the order of the rows. */
export function partsOf(rows: readonly Row[]): { part: NeedsYouPart; rows: Row[] }[] {
  return PART_ORDER.map((part) => ({ part, rows: rows.filter((row) => placeOf(row).part === part) })).filter(
    ({ rows }) => rows.length > 0,
  );
}

/**
 * The entries in the hub's order, and where it stood each question or message that has gone but
 * whose draft is kept: so a form the user is typing in does not move when its entry goes.
 */
export function rowsOf(
  entries: readonly NeedsYouEntry[],
  answers: readonly (readonly [string, Draft])[],
  messages: readonly ResendPlace[],
): Row[] {
  const rows = entries.map(rowOf);
  const listed = new Set(rows.map(({ key }) => key));
  const kept: Row[] = [
    ...answers.map(([key, { question }]): Row => ({ key, entry: null, asked: question, resend: null })),
    ...messages.map((resend): Row => ({ key: resend.id, entry: null, asked: null, resend })),
  ];
  for (const row of kept) {
    if (listed.has(row.key)) continue;
    const after = rows.findIndex((other) => isBefore(placeOf(row), placeOf(other)));
    rows.splice(after === -1 ? rows.length : after, 0, row);
  }
  return rows;
}
