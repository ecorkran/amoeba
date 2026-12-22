/** The fragment key `amoeba view` puts the code under (cli/view_command.py: CODE_FRAGMENT). */
const CODE_KEY = "code";

/**
 * Read the sign-in code from the address's fragment and take it out of the address, so it
 * is not in the browser's history or in a copied link. Returns `null` when there is none.
 * The code is held in memory only.
 */
export function takeCodeFromFragment(
  where: Pick<Window, "location" | "history">,
): string | null {
  const { location, history } = where;
  const fragment = new URLSearchParams(location.hash.replace(/^#/, ""));
  const code = fragment.get(CODE_KEY);
  if (code === null) return null;
  // The code key leaves the address whatever it held, an empty one included: the
  // address is cleaned first, then an empty code is reported as no code.
  fragment.delete(CODE_KEY);
  const rest = fragment.toString();
  history.replaceState(null, "", location.pathname + location.search + (rest === "" ? "" : `#${rest}`));
  return code === "" ? null : code;
}
