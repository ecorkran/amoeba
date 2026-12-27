import { useState } from "react";

import type { UserMessage } from "../data/message-schemas";
import { sendCancel } from "../data/message-writes";
import type { WriteFailure } from "../data/writes";

/** The cancelling of one message, by one press at a time. */
interface Cancelling {
  sending: boolean;
  /** Why the last press is not known to have cancelled it. */
  failure: WriteFailure | null;
  /** The message as the hub gave it back, for until a read has it. */
  cancelled: UserMessage | null;
  cancel: () => void;
}

/** `onCancelled` runs once the hub has cancelled it. */
export function useCancel(id: string, onCancelled?: () => void): Cancelling {
  const [sending, setSending] = useState(false);
  const [failure, setFailure] = useState<WriteFailure | null>(null);
  const [cancelled, setCancelled] = useState<UserMessage | null>(null);
  const cancel = (): void => {
    setSending(true);
    setFailure(null);
    void sendCancel(id).then((came) => {
      if (came.kind === "cancelled") {
        setCancelled(came.message);
        onCancelled?.();
      } else setFailure(came);
      setSending(false);
    });
  };
  return { sending, failure, cancelled, cancel };
}
