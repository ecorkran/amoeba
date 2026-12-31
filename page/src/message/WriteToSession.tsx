import { SessionOutcome, SessionState, Writing } from "../data/constants";
import type { EndedSessionView, ShownSession } from "../data/session-schemas";
import { Section } from "../look/Section";
import { isKept, Purpose, useMessageDrafts, type DraftPlace } from "./message-drafts";
import { MessageForm } from "./MessageForm";

/** When a message is seen, said before the user types (386 D8). */
const WRITING_WORDS: Record<Writing, string> = {
  [Writing.ToldAtOnce]: "It is told at once, and reads this when its current turn ends.",
  [Writing.WhenItChecks]:
    "It sees this when it next checks its inbox. If it is sitting at its prompt, that may be only after someone types there.",
  [Writing.Behind]: "Upgrade that machine and restart this session to write to it.",
  [Writing.Ended]: "The session that asked is not running, so nothing is told.",
};
const ENDED_WORDS = "This session has ended, so this cannot be sent to it. Your text stays here until you discard it.";

/** Whom the page writes to, and why it cannot be written to now. */
function targetOf(view: ShownSession | EndedSessionView): { place: DraftPlace; asks: string | null; held: string | null } {
  if (view.outcome === SessionOutcome.Ended) {
    const { session_id: id, member_name: name, member_id: memberId } = view.ended;
    return { place: { purpose: Purpose.Write, id, member: name ?? memberId }, asks: null, held: ENDED_WORDS };
  }
  const { session_id: id, member_name: member, report } = view.session;
  return {
    place: { purpose: Purpose.Write, id, member },
    asks: report?.state === SessionState.Waiting ? report.line : null,
    held: view.writing === Writing.Behind ? WRITING_WORDS[Writing.Behind] : null,
  };
}

/**
 * The box of a session's page. One that has ended has none, and one that is behind has only the
 * words, unless there is text that was typed before: that stays, with Send off.
 */
export function WriteToSession({ view }: { view: ShownSession | EndedSessionView }): React.JSX.Element | null {
  const { drafts } = useMessageDrafts();
  const { place, asks, held } = targetOf(view);
  const draft = drafts.get(place.id);
  const kept = draft !== undefined && isKept(draft);
  if (held !== null && !kept) {
    if (view.outcome === SessionOutcome.Ended) return null;
    return (
      <Section title="Write to it" level={3}>
        <p className="text-warn-text m-0">{held}</p>
      </Section>
    );
  }
  return (
    <Section title="Write to it" level={3}>
      <MessageForm place={place} label="Your message" asks={asks} held={held}>
        {held !== null || view.outcome === SessionOutcome.Ended ? null : (
          <p className="text-muted m-0 text-sm">{WRITING_WORDS[view.writing]}</p>
        )}
      </MessageForm>
    </Section>
  );
}
