import { useId, type ReactNode } from "react";

import { cn } from "./cn";

type HeadingLevel = 2 | 3 | 4;

interface SectionProps {
  title: string;
  /** The heading's level; nested groups use 3 and 4. */
  level?: HeadingLevel;
  /** Wrap the children, which are rows, in a list. */
  list?: boolean;
  children: ReactNode;
}

const HEADING_TAGS = { 2: "h2", 3: "h3", 4: "h4" } as const;

const HEADING_CLASSES: Record<HeadingLevel, string> = {
  2: "text-lg font-semibold",
  3: "text-base font-semibold",
  4: "text-sm font-semibold text-muted",
};

/** A heading and what it heads, so a screen reader can move from heading to heading. */
export function Section({ title, level = 2, list = false, children }: SectionProps): React.JSX.Element {
  const headingId = useId();
  const Heading = HEADING_TAGS[level];
  return (
    <section aria-labelledby={headingId} className="flex flex-col gap-2">
      <Heading id={headingId} className={cn(HEADING_CLASSES[level])}>
        {title}
      </Heading>
      {list ? <ul className="m-0 flex list-none flex-col p-0">{children}</ul> : children}
    </section>
  );
}
