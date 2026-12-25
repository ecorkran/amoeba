/** Hub reply bodies as the Python models dump them, for tests that stub the hub. */

export const MACHINES_BODY = {
  hub_door_version: 7,
  machines: [
    {
      name: "desktop",
      last_called_at: "2026-12-21T11:59:48+00:00",
      client_version: "0.5.0",
      door_version: 7,
      behind: false,
      calling: true,
      local: false,
    },
    {
      name: "laptop",
      last_called_at: "2026-12-21T10:00:00+00:00",
      client_version: "0.4.0",
      door_version: 6,
      behind: true,
      calling: false,
      local: false,
    },
  ],
};

export function sessionBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    client: "claude-code",
    directory: "/home/manta/repos/amoeba",
    started_at: "2026-12-21T10:00:00+00:00",
    heartbeat_at: "2026-12-21T11:59:55+00:00",
    push_confirmed_at: null,
    machine: "desktop",
    client_version: "0.5.0",
    door_version: 7,
    behind: false,
    report: null,
    session_id: "session-1",
    member_id: "member-1",
    member_name: "amoeba",
    programs: ["manta"],
    ...overrides,
  };
}

export function reportBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    state: "working",
    line: "Reading the plan",
    reported_at: "2026-12-21T11:48:00+00:00",
    source: "agent",
    silent: false,
    ...overrides,
  };
}

export const SESSIONS_BODY = {
  hub_door_version: 7,
  sessions: [sessionBody()],
};

/** What a reply of `session` holds beside its outcome: here, nothing on record. */
const NOTHING_ON_RECORD = {
  rejection: null,
  problems: [],
  hub_door_version: 7,
  session: null,
  ended: null,
  reports: [],
  reports_more: false,
  words: [],
  words_more: false,
  questions: [],
  questions_more: false,
  runs: [],
  runs_reported_at: null,
  runs_problem: null,
  notice: null,
  said_notice: null,
};

/** `session` for a running one, with nothing on record unless `overrides` has it. */
export function sessionViewBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return { ...NOTHING_ON_RECORD, outcome: "shown", session: sessionBody(), ...overrides };
}

/** `session` for one that is not running and last reported an hour ago. */
export function endedViewBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  const ended = {
    session_id: "session-1",
    member_id: "member-1",
    member_name: "amoeba",
    machine: "desktop",
    last_reported_at: "2026-12-21T11:00:00+00:00",
  };
  return { ...NOTHING_ON_RECORD, outcome: "ended", ended, ...overrides };
}

export function rejectedViewBody(rejection: string, ...problems: string[]): Record<string, unknown> {
  return { ...NOTHING_ON_RECORD, outcome: "rejected", rejection, problems };
}

/** One of a session's reports, as its page lists them. */
export function reportLineBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    state: "working",
    line: "Reading the plan",
    reported_at: "2026-12-21T11:48:00+00:00",
    source: "agent",
    ...overrides,
  };
}

export function wordBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    id: 412,
    session_id: "conversation-1",
    entry_uuid: "entry-1",
    machine: "desktop",
    project_id: "member-1",
    directory: "/home/manta/repos/amoeba",
    text: "design the next one",
    text_cut: false,
    question: null,
    question_cut: false,
    written_at: "2026-12-21T11:40:00+00:00",
    expires_at: "2027-01-20T11:40:00+00:00",
    ...overrides,
  };
}

export function questionBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    run_id: "run-1",
    paused_at: "review-code",
    question: "Which of the two names?",
    slice_label: null,
    state: "waiting_on_pm",
    claimed_at: "2026-12-21T11:30:00+00:00",
    updated_at: "2026-12-21T11:30:00+00:00",
    answered_by: null,
    answer: null,
    recorded_at: null,
    ...overrides,
  };
}

export function runBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    run_id: "run-1",
    pipeline: "p6-implement",
    status: "paused",
    directory: "/home/manta/repos/amoeba",
    checkpoint: null,
    ...overrides,
  };
}
