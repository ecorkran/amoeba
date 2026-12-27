import { useMemo } from "react";

import type { BoardAddress } from "../address/addresses";
import type { Reads } from "../data/use-reads";
import { BackToBoard } from "../panels/BackToBoard";
import { MachinesPanel } from "../panels/MachinesPanel";
import { groupSetup, type KnownProgram } from "./group";
import { Programs } from "./Programs";
import { StandingAnswers } from "./StandingAnswers";

interface KnownPageProps {
  reads: Reads;
  /** Whether a read failed: then the notice above says why something is not here. */
  failed: boolean;
  board: BoardAddress;
}

/** The programs once each of the reads they are made of has come, with the hub's time. */
function useSetup(reads: Reads): { programs: KnownProgram[]; hubNow: Date } | null {
  const programs = reads.allPrograms.result?.data;
  const members = reads.members.result?.data;
  const machines = reads.machines.result?.data;
  const rules = reads.rules.result?.data;
  const hubNow = reads.rules.result?.hubTime;
  const grouped = useMemo(
    () =>
      programs === undefined || members === undefined || machines === undefined || rules === undefined
        ? null
        : groupSetup({ programs, members, machines, rules }),
    [programs, members, machines, rules],
  );
  return grouped === null || hubNow === undefined ? null : { programs: grouped, hubNow };
}

/** How Amoeba is set up: what is registered, what it reads there, and what it was told (385). */
export function KnownPage({ reads, failed, board }: KnownPageProps): React.JSX.Element {
  const setup = useSetup(reads);
  const standing = reads.standing.result;
  const waiting = setup === null || standing === undefined;
  return (
    <>
      <BackToBoard board={board} />
      {waiting && !failed ? <p className="text-muted m-0">Reading…</p> : null}
      {setup === null ? null : <Programs {...setup} />}
      {standing === undefined ? null : <StandingAnswers read={standing} />}
      {reads.machines.result === undefined ? null : <MachinesPanel read={reads.machines.result} />}
    </>
  );
}
