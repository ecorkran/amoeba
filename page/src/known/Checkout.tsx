import { RulesState } from "../data/constants";
import type { RulesFile } from "../data/known-schemas";
import { Age } from "../look/Age";
import { Day } from "../look/Day";
import { MarkerState, StateMarker } from "../look/StateMarker";
import type { CheckoutRow, KnownCheckout } from "./group";
import { SHORT_COMMIT_CHARS, STATE_WORDS } from "./words";

interface FilesProps {
  files: readonly RulesFile[];
  hubNow: Date;
}

/** The rules files in the order they are read, folded under their number. */
function Files({ files, hubNow }: FilesProps): React.JSX.Element {
  return (
    <details>
      <summary className="cursor-pointer">
        {files.length} rules {files.length === 1 ? "file" : "files"}
      </summary>
      <ul className="border-border m-0 mt-1 flex list-none flex-col gap-1 border-l-2 p-0 pl-3">
        {files.map((file) => (
          <li key={file.path} className="flex flex-col gap-x-4 sm:flex-row sm:items-baseline">
            <span className="min-w-0 grow font-mono wrap-anywhere">{file.path}</span>
            <span className="text-muted flex shrink-0 gap-x-4">
              <span className="whitespace-nowrap">{file.chars.toLocaleString()} characters</span>
              <Day at={file.changed_at} hubNow={hubNow} before="changed" />
            </span>
          </li>
        ))}
      </ul>
    </details>
  );
}

interface ReadAtProps {
  /** Null when the branch is not known. */
  target: string | null;
  /** Null when nothing was read there. */
  commit?: string;
  reportedAt: Date;
  hubNow: Date;
}

/** `main at 4f0c21e, as reported 2m ago`. */
function ReadAt({ target, commit, reportedAt, hubNow }: ReadAtProps): React.JSX.Element {
  return (
    <span className="wrap-anywhere">
      {target === null ? null : <span className="font-mono">{target}</span>}
      {commit === undefined ? null : (
        <>
          {" at "}
          <span className="font-mono">{commit.slice(0, SHORT_COMMIT_CHARS)}</span>
        </>
      )}
      {target === null ? null : ", "}
      <Age since={reportedAt} hubNow={hubNow} before="as reported" after="ago" />
    </span>
  );
}

/** What is known of the checkout's rules files, or why they are not. */
function Rules({ row, hubNow }: { row: CheckoutRow; hubNow: Date }): React.JSX.Element {
  switch (row.state) {
    case RulesState.NoRules:
      return <StateMarker state={MarkerState.Unknown} text={STATE_WORDS[row.state]} />;
    case RulesState.NotReported:
      return (
        <>
          <StateMarker state={MarkerState.Attention} text={STATE_WORDS[row.state]} />
          <span className="text-muted">
            A machine reports while a session or an <code className="font-mono">amoeba</code> command runs on it.
          </span>
        </>
      );
    case RulesState.Unreadable:
      return (
        <>
          <ReadAt target={row.target} reportedAt={row.reported_at} hubNow={hubNow} />
          <StateMarker state={MarkerState.Attention} text={STATE_WORDS[row.state]} />
          <span className="whitespace-pre-wrap wrap-anywhere">{row.problem}</span>
          <span className="text-muted">Amoeba declines questions there until that is fixed.</span>
        </>
      );
    case RulesState.Listed:
      return (
        <>
          <ReadAt target={row.target} commit={row.commit} reportedAt={row.reported_at} hubNow={hubNow} />
          <Files files={row.files} hubNow={hubNow} />
        </>
      );
  }
}

/** One checkout: its machine and path, then its rules files or the state they are in. */
export function Checkout({ checkout, hubNow }: { checkout: KnownCheckout; hubNow: Date }): React.JSX.Element {
  const { row, behind } = checkout;
  return (
    <li className="flex flex-col gap-1 text-sm">
      <span className="flex flex-wrap items-baseline gap-x-4">
        <span className="text-base font-medium wrap-anywhere">{row.machine}</span>
        {behind ? <StateMarker state={MarkerState.Attention} text="behind" /> : null}
        <span className="text-muted min-w-0 font-mono wrap-anywhere">{row.path}</span>
      </span>
      <Rules row={row} hubNow={hubNow} />
    </li>
  );
}
