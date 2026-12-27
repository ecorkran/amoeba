import type { UserMessage } from "../data/message-schemas";
import { WholeText } from "../session/WordRow";

/** One text of a message, after whose it is. */
function Part({ whose, text }: { whose: string; text: string }): React.JSX.Element {
  return (
    <div>
      <p className="text-muted m-0 text-sm font-semibold wrap-anywhere">{whose}</p>
      <WholeText text={text} cut={false} />
    </div>
  );
}

/** The line a message answers, the user's words and the agent's answer, each with whose it is. */
export function MessageTexts({ message }: { message: UserMessage }): React.JSX.Element {
  const { question, text, reply, member } = message;
  return (
    <div className="border-border flex flex-col gap-2 border-l-2 pl-3">
      {question === null ? null : <Part whose={`${member.name} asked:`} text={question} />}
      <Part whose="You wrote:" text={text} />
      {reply === null ? null : <Part whose={`${member.name} answered:`} text={reply} />}
    </div>
  );
}
