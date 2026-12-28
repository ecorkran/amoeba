import { useState } from "react";

import type { ActivityFilters } from "../address/filters";
import type { ActivityListed, ReadThrough } from "../data/activity-list";
import { ActivityOutcome } from "../data/constants";
import type { ActivityRead } from "../data/use-activity";
import { sendMarkRead, type WriteFailure } from "../data/writes";
import { Button } from "../look/Button";
import { Section } from "../look/Section";
import { ActivityPart } from "./ActivityPart";

function failureWords(failure: WriteFailure): string {
  switch (failure.kind) {
    case "not_taken":
      return `The hub marked nothing read: ${failure.message}`;
    case "signed_out":
      return "Nothing was marked read: you are signed out. Run amoeba view to sign in.";
    case "unknown":
      return `No answer from the hub: ${failure.reason}. They may have been marked read; the next read shows it.`;
  }
}

interface MarkReadProps {
  count: number;
  /** The last answer and the last case to mark: the newest when the list was read. */
  through: ReadThrough;
  /** Read again what marking changed. */
  onMarked: () => Promise<unknown>;
}

/** Marks every unread answer and case of the read on screen, those on later pages too (384 D4). */
function MarkRead({ count, through, onMarked }: MarkReadProps): React.JSX.Element {
  const [sending, setSending] = useState(false);
  const [failure, setFailure] = useState<WriteFailure | null>(null);
  const mark = async (): Promise<void> => {
    setSending(true);
    setFailure(null);
    const came = await sendMarkRead(through);
    setFailure(came);
    if (came === null) await onMarked();
    setSending(false);
  };
  return (
    <div className="flex flex-col items-start gap-2">
      <Button disabled={sending} className="border-accent bg-accent-soft font-semibold" onClick={() => void mark()}>
        Mark {count} read
      </Button>
      {failure === null ? null : (
        <p role="alert" className="m-0 wrap-anywhere">
          {failureWords(failure)}
        </p>
      )}
    </div>
  );
}

interface UnreadPartProps {
  read: ActivityRead;
  /** The filters of the list below, which a press on a line adds to. */
  filters: ActivityFilters;
  onMarked: () => Promise<unknown>;
}

function Listed({ list, read, filters, onMarked }: UnreadPartProps & { list: ActivityListed }): React.JSX.Element | null {
  const { result, older } = read;
  const { unreadCount, readThrough } = list;
  if (result === undefined || unreadCount === null || unreadCount === 0) return null;
  return (
    <Section title="While you were away">
      {readThrough === null ? null : <MarkRead count={unreadCount} through={readThrough} onMarked={onMarked} />}
      <ActivityPart
        list={list}
        receivedAt={result.receivedAt}
        hubNow={result.hubTime}
        older={older}
        filters={filters}
        empty={null}
      />
    </Section>
  );
}

/** The answers recorded and the cases decided since the PM last marked them read; nothing when there are none. */
export function UnreadPart(props: UnreadPartProps): React.JSX.Element | null {
  const list = props.read.result?.data;
  if (list === undefined) return null;
  if (list.outcome === ActivityOutcome.Rejected) {
    return (
      <p role="alert" className="m-0 wrap-anywhere">
        The unread answers and cases could not be listed: {list.problems.join(" ")}
      </p>
    );
  }
  return <Listed {...props} list={list} />;
}
