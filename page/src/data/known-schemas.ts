import { z } from "zod";

import { ConsumedMode, RulesState } from "./constants";
import { hubTimestamp, standingRowSchema } from "./schemas";

/** `operations/list_registry.py: DependencyRef`. */
const dependencyRefSchema = z.object({
  /** The id of the member it depends on. */
  provider: z.string(),
  consumed: z.enum(ConsumedMode),
  /** The one program this dependency is in. */
  program: z.string(),
});

/** `operations/list_registry.py: MemberRow`, the keys the page shows. */
const memberRowSchema = z.object({
  project_id: z.string(),
  name: z.string(),
  programs: z.array(z.string()),
  depends_on: z.array(dependencyRefSchema),
});

/** `operations/list_registry.py: MembersView`. */
export const membersViewSchema = z.object({ members: z.array(memberRowSchema) });

/** `operations/list_registry.py: StandingView`. */
export const standingViewSchema = z.object({ standing: z.array(standingRowSchema) });

/** `operations/rules_document.py: RulesFile`. */
const rulesFileSchema = z.object({
  path: z.string(),
  chars: z.number().int(),
  /** `git`'s time, not the hub's. */
  changed_at: hubTimestamp,
});

const ofMember = { member_id: z.string(), member_name: z.string() };
const ofCheckout = {
  ...ofMember,
  checkout_id: z.number().int(),
  machine: z.string(),
  path: z.string(),
};

/** `operations/list_rules.py: RulesRow`: what each state has. */
const rulesRowSchema = z.discriminatedUnion("state", [
  z.object({ state: z.literal(RulesState.NoCheckout), ...ofMember }),
  z.object({ state: z.literal(RulesState.NoRules), ...ofCheckout }),
  z.object({ state: z.literal(RulesState.NotReported), ...ofCheckout }),
  z.object({
    state: z.literal(RulesState.Unreadable),
    ...ofCheckout,
    reported_at: hubTimestamp,
    /** The branch that was to be read; null when that is not known either. */
    target: z.string().nullable(),
    problem: z.string(),
  }),
  z.object({
    state: z.literal(RulesState.Listed),
    ...ofCheckout,
    reported_at: hubTimestamp,
    target: z.string(),
    commit: z.string(),
    /** In the order they are read. */
    files: z.array(rulesFileSchema),
  }),
]);

/** `operations/list_rules.py: RulesView`. */
export const rulesViewSchema = z.object({ rules: z.array(rulesRowSchema) });

export type DependencyRef = z.output<typeof dependencyRefSchema>;
export type MembersView = z.output<typeof membersViewSchema>;
export type StandingRow = z.output<typeof standingRowSchema>;
export type StandingView = z.output<typeof standingViewSchema>;
export type RulesFile = z.output<typeof rulesFileSchema>;
export type RulesRow = z.output<typeof rulesRowSchema>;
export type RulesView = z.output<typeof rulesViewSchema>;
