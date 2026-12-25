import { formatAge } from "./format-age";

interface AgeProps {
  /** The moment the age counts from. */
  since: Date;
  /** The hub's time, from its `Amoeba-Hub-Time` header: never the browser's clock. */
  hubNow: Date;
  /** Words before the age, such as `up` or `last call`. */
  before?: string;
  /** Words after the age, such as `ago`. */
  after?: string;
}

/** An age worked out from the hub's time, so a browser with a wrong clock shows the right one. */
export function Age({ since, hubNow, before, after }: AgeProps): React.JSX.Element {
  const age = formatAge((hubNow.getTime() - since.getTime()) / 1000);
  return (
    <time dateTime={since.toISOString()} className="whitespace-nowrap">
      {[before, age, after].filter((part) => part !== undefined).join(" ")}
    </time>
  );
}
