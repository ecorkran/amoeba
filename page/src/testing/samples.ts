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
