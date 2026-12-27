import type { SaidRecord } from "../data/session-schemas";
import { Moment } from "../look/Moment";

/** A word longer than this, or of more than one line, is cut in the list and opens in place. */
const LONG_WORD_CHARS = 160;

function isLong(word: SaidRecord): boolean {
  return word.text.length > LONG_WORD_CHARS || word.text.includes("\n");
}

function WordHead({ word, hubNow }: { word: SaidRecord; hubNow: Date }): React.JSX.Element {
  return (
    <span className="text-muted mr-3 text-sm">
      said {word.id} · <Moment at={word.written_at} hubNow={hubNow} />
    </span>
  );
}

/** A recorded text, and that the record was cut when it was. */
export function WholeText({ text, cut }: { text: string; cut: boolean }): React.JSX.Element {
  return (
    <p className="m-0 whitespace-pre-wrap wrap-anywhere">
      {text}
      {cut ? <span className="text-muted"> (the record holds only this much)</span> : null}
    </p>
  );
}

/**
 * One of the user's recorded words. A long one, or one with the agent's text before it, is
 * a disclosure: closed it shows the start, open the whole of both, each with whose it is.
 */
export function WordRow({ word, hubNow }: { word: SaidRecord; hubNow: Date }): React.JSX.Element {
  if (word.question === null && !isLong(word)) {
    return (
      <li className="py-1 wrap-anywhere">
        <WordHead word={word} hubNow={hubNow} />
        {word.text}
      </li>
    );
  }
  return (
    <li className="py-1">
      <details className="group">
        <summary className="cursor-pointer wrap-anywhere">
          <WordHead word={word} hubNow={hubNow} />
          <span className="line-clamp-2 group-open:hidden">{word.text}</span>
        </summary>
        <div className="border-border mt-1 flex flex-col gap-2 border-l-2 pl-3">
          {word.question === null ? null : (
            <div className="text-muted">
              <p className="m-0 text-sm font-semibold">The agent wrote, before your words:</p>
              <WholeText text={word.question} cut={word.question_cut} />
            </div>
          )}
          <div>
            <p className="text-muted m-0 text-sm font-semibold">You said:</p>
            <WholeText text={word.text} cut={word.text_cut} />
          </div>
        </div>
      </details>
    </li>
  );
}
