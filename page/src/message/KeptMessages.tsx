import { useState } from "react";

import { Card } from "../look/Card";
import { isKept, Purpose, useMessageDrafts } from "./message-drafts";
import { MessageForm } from "./MessageForm";

const PICK_LATER = "Pick the session it goes to on Needs you, once you are signed in.";

/**
 * The messages that were not sent when the page was signed out, which reads nothing then: the
 * text is not lost, and can be sent once another window has signed the browser in.
 */
export function KeptMessages(): React.JSX.Element | null {
  const { drafts } = useMessageDrafts();
  // Those there were at the sign-out: one that is sent from here stays, to say so.
  const [ids] = useState(() => [...drafts].filter(([, draft]) => isKept(draft)).map(([id]) => id));
  const kept = ids.flatMap((id) => drafts.get(id) ?? []);
  if (kept.length === 0) return null;
  return (
    <ul aria-label="Kept messages" className="m-0 flex list-none flex-col gap-3 p-0">
      {kept.map(({ place, picked, question }) => (
        <li key={place.id}>
          <Card>
            <MessageForm
              place={place}
              label={`Your message to ${place.member}`}
              asks={question}
              held={place.purpose === Purpose.Resend && picked === null ? PICK_LATER : null}
            />
          </Card>
        </li>
      ))}
    </ul>
  );
}
