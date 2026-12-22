import type { ReactNode } from "react";

import { Card } from "../look/Card";
import type { StopReason, Trouble } from "../session/page-state";

const SIGN_IN_COMMAND = "amoeba view";

function Command(): React.JSX.Element {
  return <code className="font-mono">{SIGN_IN_COMMAND}</code>;
}

function NoticeCard({ children, alert = false }: { children: ReactNode; alert?: boolean }): React.JSX.Element {
  return (
    <Card role={alert ? "alert" : "status"} className="flex flex-col gap-2">
      {children}
    </Card>
  );
}

/** The wording of the page for a sign-in that is not there (380 UI Specifications). */
export function SignInNotice({ reason }: { reason: StopReason }): React.JSX.Element {
  switch (reason.kind) {
    case "signed_out":
      return (
        <NoticeCard alert>
          <p className="m-0">
            Run <Command /> to sign in.
          </p>
        </NoticeCard>
      );
    case "code_refused":
      return (
        <NoticeCard alert>
          <p className="m-0">
            Run <Command /> to sign in.
          </p>
          <p className="text-muted m-0">This link was already used or has ended.</p>
        </NoticeCard>
      );
    case "sign_in_hub_error":
      return (
        <NoticeCard alert>
          <p className="m-0">{reason.message}</p>
          <p className="text-muted m-0">Once that is fixed, open the same link again.</p>
        </NoticeCard>
      );
    case "sign_in_no_answer":
      return (
        <NoticeCard alert>
          <p className="m-0">The hub did not answer the sign-in.</p>
          <p className="text-muted m-0">
            Run <Command /> again: the link may already have been used.
          </p>
        </NoticeCard>
      );
  }
}

export function SigningInNotice(): React.JSX.Element {
  return (
    <NoticeCard>
      <p className="m-0">Signing in…</p>
    </NoticeCard>
  );
}

/** When the hub was last read, as the clock on the wall of the browser's machine. */
function timeOf(moment: number): string {
  return new Date(moment).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

/** A line above the data when the hub does not answer or answers with an error. */
export function TroubleNotice({ trouble }: { trouble: Trouble }): React.JSX.Element {
  if (trouble.kind === "hub_error") {
    return (
      <NoticeCard alert>
        <p className="m-0">The hub answered with an error: {trouble.message}</p>
      </NoticeCard>
    );
  }
  return (
    <NoticeCard alert>
      <p className="m-0">
        Cannot reach the hub{trouble.lastGoodAt === null ? "" : ` since ${timeOf(trouble.lastGoodAt)}`}. Still
        trying.
      </p>
    </NoticeCard>
  );
}
