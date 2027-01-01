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
  messages: [],
  messages_more: false,
  writing: null,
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
  return { ...NOTHING_ON_RECORD, outcome: "shown", session: sessionBody(), writing: "when_it_checks", ...overrides };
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
    source: "session",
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

/** `needs_you`: nothing waits, and one machine reported a minute ago. */
export function needsYouBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    outcome: "listed",
    rejection: null,
    problems: [],
    notice: null,
    entries: [],
    machines: [reportedMachineBody()],
    measure: [periodBody()],
    ...overrides,
  };
}

/** One period of the measure of `needsYouBody`. */
export function periodBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    since: "2026-12-20T12:00:00+00:00",
    until: "2026-12-21T12:00:00+00:00",
    reached: 0,
    took_recommendation: 0,
    settled: 0,
    ...overrides,
  };
}

export function reportedMachineBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    name: "desktop",
    last_called_at: "2026-12-21T11:59:48+00:00",
    runs_reported_at: "2026-12-21T11:59:00+00:00",
    runs_problem: null,
    waiting_work: [],
    ...overrides,
  };
}

/** The question of `questionBody` as an entry of `needs_you`. */
export function questionEntryBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    kind: "question",
    part: "decide",
    stalls: "run",
    since: "2026-12-21T11:30:00+00:00",
    member: { id: "member-1", name: "amoeba" },
    programs: ["manta"],
    machine: "desktop",
    text: "Which of the two names?",
    commands: ['amoeba answer run-1 --paused-at review-code --text "<your answer>"'],
    run_on: null,
    run: entryRunBody(),
    session: null,
    message: null,
    case: null,
    ...overrides,
  };
}

/** A question that an agent left at the end of its turn, whose session waits. `held` changes the case itself. */
export function caseEntryBody(
  overrides: Record<string, unknown> = {},
  held: Record<string, unknown> = {},
): Record<string, unknown> {
  return questionEntryBody({
    kind: "case",
    stalls: "session",
    text: "Should the page keep the old layout?",
    commands: [],
    run: null,
    case: {
      case: 21,
      reason: "left_to_pm",
      not_judged: false,
      why: "The layout is a matter of taste.",
      recommendation: "Use the new layout.",
      can_take: true,
      looked_at: [{ name: "git_history", known: true, fact: "3 commits since v0.26.8" }],
      writing: "told_at_once",
      session: { session_id: "session-1", client: "claude-code", directory: "/home/manta/repos/amoeba" },
      mandate: null,
      ...held,
    },
    ...overrides,
  });
}

export function entryRunBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    run_id: "run-1",
    paused_at: "review-code",
    directory: "/home/manta/repos/amoeba",
    slice_label: null,
    waiting_reason: null,
    waiting_detail: null,
    answer: null,
    resume_detail: null,
    pipeline: null,
    checkpoint_kind: null,
    problem: null,
    ...overrides,
  };
}

/** `answer` from the page: recorded as number 41, and waiting for desktop's next call. */
export function answerRecordedBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    result: {
      outcome: "recorded",
      rejection: null,
      key: { run_id: "run-1", paused_at: "review-code" },
      answer_seq: 41,
      resume: null,
      problems: [],
      waiting_on_machine: { machine: "desktop", last_called_at: "2026-12-21T10:00:00+00:00" },
      case: null,
      ...overrides,
    },
    claim: null,
  };
}

/** `answer` for a case from the page: recorded as said 71, and its session told. `answered` changes what was told. */
export function caseAnsweredBody(answered: Record<string, unknown> = {}): Record<string, unknown> {
  return answerRecordedBody({
    key: null,
    answer_seq: null,
    waiting_on_machine: null,
    case: { number: 21, said: 71, words: "Keep it.", writing: "told_at_once", message: "user:71", stays_open: false, ...answered },
  });
}

export function dismissResultBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    outcome: "dismissed",
    rejection: null,
    key: { run_id: "run-1", paused_at: "review-code" },
    closed_reason: "dismissed",
    closed_detail: "Not needed",
    problems: [],
    case: null,
    ...overrides,
  };
}

/** `carry_stop`: the mandate ended now, while a run of it was under way. */
export function carryStopBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return { outcome: "stopped", rejection: null, problems: [], mandate: null, run: "amoeba-m3-320-build-1", ...overrides };
}

/** One of the user's messages: open, two minutes old, to session-1, answering no line. */
/** A mandate that stands, as `list mandates` gives it. */
export function mandateBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    mandate: 5,
    member: { id: "member-amoeba", name: "amoeba" },
    machine: "macbook",
    directory: "/Users/manta/repos/amoeba",
    conversation: "conversation-1",
    parts: {
      initiative: 320,
      order: "slices",
      through: "build",
      last_slice: null,
      stops: [{ slice: 328, phase: "design", passed: false }],
      conditions: [],
    },
    said: [412],
    words: "carry on with 320, each slice end to end, stop before 328",
    given_via: "mcp",
    given_at: "2026-12-21T09:00:00Z",
    state: "standing",
    hold: null,
    end_reason: null,
    ended_via: null,
    state_changed_at: "2026-12-21T09:00:00Z",
    closes_at: "2026-12-28T11:19:00Z",
    steps_left: 8,
    step: {
      slice: 326,
      phase: "build",
      number: 3,
      attempt: 1,
      run_id: "amoeba-m5-326-build-1",
      state: "claimed",
      claimed_at: "2026-12-21T11:19:00Z",
      ended_at: null,
    },
    session_lives: true,
    ...overrides,
  };
}

/** `list mandates`, with no mandate unless said. */
export function mandatesBody(mandates: unknown[] = [], overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return { decides: true, notice: null, mandates, ...overrides };
}

/** `give_mandate`, done. */
export function givenBody(): Record<string, unknown> {
  return { outcome: "given", rejection: null, problems: [], mandate: mandateBody(), message: messageBody({ mandate: 5 }) };
}

/** `give_mandate`, refused for a reason of the hub's. */
export function giveRejectedBody(rejection: string, ...problems: string[]): Record<string, unknown> {
  return { outcome: "rejected", rejection, problems, mandate: null, message: null };
}

export function messageBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    id: "user:413",
    said: 413,
    member: { id: "member-1", name: "amoeba" },
    session_id: "session-1",
    machine: "desktop",
    text: "Hold it until Friday.",
    question: null,
    state: "open",
    reason: null,
    created_at: "2026-12-21T11:58:00+00:00",
    state_changed_at: "2026-12-21T11:58:00+00:00",
    expires_at: "2026-12-22T11:58:00+00:00",
    reply: null,
    case: null,
    mandate: null,
    ...overrides,
  };
}

/** The message of `messageBody`, undelivered since a minute ago, as an entry of `needs_you`. */
export function undeliveredEntryBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  const since = "2026-12-21T11:59:00+00:00";
  return questionEntryBody({
    kind: "undelivered_message",
    stalls: "none",
    since,
    text: null,
    commands: ["amoeba view"],
    run: null,
    message: messageBody({ session_id: "session-gone", state: "undelivered", state_changed_at: since, ...overrides }),
  });
}

/** `write_to_session`: sent, as this message. */
export function sentBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  return { outcome: "sent", rejection: null, problems: [], message: messageBody(overrides) };
}

/** `cancel_message`: the message, cancelled now. */
export function cancelledBody(overrides: Record<string, unknown> = {}): Record<string, unknown> {
  const now = { state: "cancelled", state_changed_at: "2026-12-21T12:00:00+00:00" };
  return { outcome: "cancelled", rejection: null, problems: [], message: messageBody({ ...now, ...overrides }) };
}

/** Either of the two, rejected. */
export function messageRejectedBody(rejection: string, ...problems: string[]): Record<string, unknown> {
  return { outcome: "rejected", rejection, problems, message: null };
}
