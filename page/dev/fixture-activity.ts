import { z } from "zod";

import type { ActivityFixture, FixtureRoute } from "./fixture-schema.ts";

/** How many lines a reply holds (operations/activity.py: ACTIVITY_PAGE_SIZE). */
const PAGE_SIZE = 50;
const ANSWER_KINDS: readonly string[] = ["amoeba_answer", "pm_answer"];

const requestSchema = z.object({
  record: z.string().optional(),
  program: z.string().optional(),
  member: z.string().optional(),
  machine: z.string().optional(),
  kind: z.string().optional(),
  unread: z.literal(true).optional(),
  before: z.string().optional(),
});
type ActivityRequest = z.output<typeof requestSchema>;
type Line = ActivityFixture["lines"][number];

const NOTHING = {
  rejection: null,
  problems: [],
  notice: null,
  lines: [],
  next: null,
  marker: null,
  unread_count: null,
  read_through: null,
  record: null,
};

function done(result: Partial<Record<keyof typeof NOTHING, unknown>> & { outcome: string }): FixtureRoute {
  return { status: 200, body: { outcome: "done", result: { ...NOTHING, ...result } } };
}

function rejected(rejection: string, problem: string): FixtureRoute {
  return done({ outcome: "rejected", rejection, problems: [problem] });
}

/** Whether a line passes each filter that names something. */
const MATCHES = {
  program: (line: Line, program: string) => line.programs.includes(program),
  member: (line: Line, member: string) =>
    [line.member, line.to].some((each) => each !== null && (each.id === member || each.name === member)),
  machine: (line: Line, machine: string) => line.machine === machine,
} as const;
const NAMES = ["program", "member", "machine"] as const;

function positionOf(line: Line): string {
  return [line.at, line.event, line.id].join(",");
}

/** What the hub would give for `document`, with the answers up to `marker` marked read. */
export function activityReply(activity: ActivityFixture, document: unknown, marker: number): FixtureRoute {
  const parsed = requestSchema.safeParse(document);
  if (!parsed.success) return rejected("malformed", z.prettifyError(parsed.error));
  const request: ActivityRequest = parsed.data;
  if (request.record !== undefined) {
    const found = activity.records[request.record];
    if (found !== undefined) return done({ outcome: "shown", ...found });
    return rejected("no_such_record", `nothing is kept as ${request.record}: it was never given, or it was withdrawn or has expired`);
  }
  for (const name of NAMES) {
    const value = request[name];
    // The set knows only what its lines name.
    if (value !== undefined && !activity.lines.some((line) => MATCHES[name](line, value))) {
      return rejected(`unknown_${name}`, `no ${name} is named ${value}`);
    }
  }
  const unread = activity.lines.filter((line) => ANSWER_KINDS.includes(line.kind) && Number(line.id) > marker);
  const matching = (request.unread === true ? unread : activity.lines)
    .filter((line) => request.kind === undefined || line.kind === request.kind)
    .filter((line) => NAMES.every((name) => request[name] === undefined || MATCHES[name](line, request[name])));
  const start = request.before === undefined ? 0 : matching.findIndex((line) => positionOf(line) === request.before) + 1;
  const lines = matching.slice(start, start + PAGE_SIZE);
  const last = lines.at(-1);
  const narrowed = ["before", "kind", ...NAMES].some((name) => request[name as keyof ActivityRequest] !== undefined);
  return done({
    outcome: "listed",
    notice: lines.length === 0 ? null : activity.notice,
    lines,
    next: last !== undefined && matching.length > start + PAGE_SIZE ? positionOf(last) : null,
    ...(request.unread === true && {
      marker,
      unread_count: unread.length,
      read_through: narrowed || unread.length === 0 ? null : Math.max(...unread.map((line) => Number(line.id))),
    }),
  });
}
