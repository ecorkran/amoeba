/** Under a list the hub cut (382 D4). */
export function OlderNotShown({ more }: { more: boolean }): React.JSX.Element | null {
  return more ? <p className="text-muted m-0 text-sm">Older ones are not shown.</p> : null;
}
