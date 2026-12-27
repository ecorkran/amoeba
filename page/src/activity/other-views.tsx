import type { ActivityRecord } from "../data/activity-schemas";
import { type ActivityKind, SaidSource, StandingReach } from "../data/constants";
import { plainWords, Speaker } from "./events";
import { Fact, Facts, Member, Program, Text, useRecordContext, When } from "./record-parts";

/** The view a record of this kind holds. */
type Holding<View extends string> = Extract<ActivityRecord, Record<View, unknown>>;
type Standing = Holding<"standing">["standing"];
type Wake = Holding<"wake">["wake"];

function Reach({ standing }: { standing: Standing }): React.JSX.Element {
  switch (standing.reach) {
    case StandingReach.All:
      return <>every member</>;
    case StandingReach.Program:
      return <Program program={standing.program} />;
    case StandingReach.Member:
      return <Member member={{ id: standing.member, name: standing.member_name }} />;
  }
}

export function StandingRecord({ standing }: { standing: Standing }): React.JSX.Element {
  return (
    <>
      <Facts>
        <Fact label="For">
          <Reach standing={standing} />
        </Fact>
        <Fact label="State">{standing.withdrawn_at === null ? "active" : "withdrawn"}</Fact>
        <When label="Given" at={standing.given_at} />
        <When label="Withdrawn" at={standing.withdrawn_at} />
      </Facts>
      <Text label="Answer" speaker={Speaker.Pm}>
        {standing.text}
      </Text>
      <Text label="Why it was withdrawn" speaker={Speaker.Pm}>
        {standing.withdraw_reason}
      </Text>
    </>
  );
}

export function ReleaseRecord({ release }: { release: Holding<"release">["release"] }): React.JSX.Element {
  return (
    <>
      <Facts>
        <Fact label="Version">{release.version ?? "none yet"}</Fact>
        <Fact label="Commit">
          <span className="font-mono">{release.commit}</span>
        </Fact>
        <When label="Reported" at={release.reported_at} />
        <When label="Versioned" at={release.versioned_at} />
        <Fact label="Touched">{release.touched.length === 0 ? null : release.touched.join(", ")}</Fact>
      </Facts>
      <Text label="What changed" speaker={Speaker.Agent}>
        {release.changed}
      </Text>
    </>
  );
}

/** How a wake stands, in the words of its line (operations/activity_models.py: ActivityState). */
function standingOf(wake: Wake, hubNow: Date): string {
  if (wake.outcome !== null) return plainWords(wake.outcome);
  return wake.deadline_at <= hubNow ? "overdue" : "running";
}

export function WakeRecord({ wake }: { wake: Wake }): React.JSX.Element {
  const { hubNow } = useRecordContext();
  return (
    <Facts>
      <Fact label="State">{standingOf(wake, hubNow)}</Fact>
      <Fact label="Directory">{wake.directory}</Fact>
      <When label="Started" at={wake.started_at} />
      <When label="Must end by" at={wake.deadline_at} />
      <When label="Ended" at={wake.ended_at} />
      <Fact label="Exit code">{wake.exit_code === null ? null : wake.exit_code.toString()}</Fact>
      <Fact label="In detail">{wake.detail}</Fact>
    </Facts>
  );
}

export function ReportRecord({ report }: { report: Holding<"report">["report"] }): React.JSX.Element {
  return (
    <>
      <Facts>
        <Fact label="State">{report.state}</Fact>
        <When label="Reported" at={report.reported_at} />
        <Fact label="Written by">{`the ${report.source}`}</Fact>
      </Facts>
      <Text label="Line" speaker={Speaker.Agent}>
        {report.line}
      </Text>
    </>
  );
}

/** The PM's own words, after the agent's text they answer. */
export function SaidRecordPart({ said }: { said: Extract<ActivityRecord, { kind: typeof ActivityKind.Said }>["said"] }): React.JSX.Element {
  return (
    <>
      <Facts>
        <When label="Said" at={said.written_at} />
        {said.source === SaidSource.Page ? (
          <Fact label="Typed">on Amoeba's page</Fact>
        ) : (
          <Fact label="Directory">{said.directory}</Fact>
        )}
        <When label="Kept until" at={said.expires_at} />
      </Facts>
      <Text label="Before the words" speaker={Speaker.Agent} cut={said.question_cut}>
        {said.question}
      </Text>
      <Text label="The words" speaker={Speaker.Pm} cut={said.text_cut}>
        {said.text}
      </Text>
    </>
  );
}
