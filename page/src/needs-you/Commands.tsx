interface CommandsProps {
  commands: readonly string[];
  /** The machine they must run on; `null` when any joined one will do. */
  runOn: string | null;
}

/** Commands to copy, each on its own line and wrapping, with where to run them. */
export function Commands({ commands, runOn }: CommandsProps): React.JSX.Element | null {
  if (commands.length === 0) return null;
  return (
    <div className="flex flex-col gap-1 text-sm">
      <span className="text-muted">{runOn === null ? "Run on any machine:" : `Run on ${runOn}:`}</span>
      {commands.map((command) => (
        <code key={command} className="font-mono whitespace-pre-wrap wrap-anywhere">
          {command}
        </code>
      ))}
    </div>
  );
}
