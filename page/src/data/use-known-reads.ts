import { useQuery } from "@tanstack/react-query";

import type { Address } from "../address/addresses";
import type { MembersView, RulesView, StandingView } from "./known-schemas";
import { pageRead, type PageRead } from "./page-read";
import { polling } from "./polling";
import { readAllPrograms, readMembers, readRules, readStanding, type ReadError, type ReadResult } from "./reads";
import type { ProgramsView } from "./schemas";

const ALL_PROGRAMS_KEY = ["view", "all_programs"] as const;
const MEMBERS_KEY = ["view", "members"] as const;
const STANDING_KEY = ["view", "standing"] as const;
const RULES_KEY = ["view", "rules"] as const;

/** What the page shows how Amoeba is set up from, beside the board's `list machines`. */
export interface KnownReads {
  /** Every program, those with no members too. */
  allPrograms: PageRead<ProgramsView>;
  members: PageRead<MembersView>;
  standing: PageRead<StandingView>;
  rules: PageRead<RulesView>;
}

/** Read how Amoeba is set up, while that part of the page is on screen. */
export function useKnownReads(enabled: boolean, shown: Address): KnownReads {
  const onScreen = polling(enabled && shown.kind === "known");
  const allPrograms = useQuery<ReadResult<ProgramsView>, ReadError>({
    queryKey: ALL_PROGRAMS_KEY,
    queryFn: readAllPrograms,
    ...onScreen,
  });
  const members = useQuery<ReadResult<MembersView>, ReadError>({
    queryKey: MEMBERS_KEY,
    queryFn: readMembers,
    ...onScreen,
  });
  const standing = useQuery<ReadResult<StandingView>, ReadError>({
    queryKey: STANDING_KEY,
    queryFn: readStanding,
    ...onScreen,
  });
  const rules = useQuery<ReadResult<RulesView>, ReadError>({
    queryKey: RULES_KEY,
    queryFn: readRules,
    ...onScreen,
  });
  return {
    allPrograms: pageRead(allPrograms),
    members: pageRead(members),
    standing: pageRead(standing),
    rules: pageRead(rules),
  };
}
