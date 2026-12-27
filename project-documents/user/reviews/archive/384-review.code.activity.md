---
docType: review
layer: project
reviewType: code
slice: activity
projectRules: [general.md, typescript.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/384-slice.activity.md
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261226
dateUpdated: 20261226
reviewedSha: 6ec91b6e15c18decb6988fb0571d0ae2ce847c1d
reviewedBlob: 279b0464027f68978efd69b18aa4dbeec0d67b6f
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "page/src/data/use-activity-reads.ts"
  - "page/src/data/polling.ts"
  - "page/src/activity/filters.test.tsx"
searches:
  - "grep useActivityReads|menus|Menus in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep QueryClient|refetchOnWindowFocus|refetchOnMount|staleTime|gcTime|focusManager|refetchOnReconnect in /Users/manta/source/repos/manta/amoeba/page/src"
  - "grep (?i)menus?.*(read|poll)|(read|poll).*menus? in /Users/manta/source/repos/manta/amoeba"
turns: 7
promptTokens: 89788
cachedTokens: 59593
cacheWriteTokens: 30189
completionTokens: 2344
durationSeconds: 17.8
costUsd: 0.15148
runId: run-20261227-p6-fcbb5745
squadronVersion: 0.26.5
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "\"Mark N read\" re-reads every open older page of the full list"
    location: "page/src/activity/ActivityPage.tsx:71"
  - id: F002
    severity: pass
    category: documentation-drift
    summary: "The menus comment now matches the refetch behaviour"
    location: "page/src/data/use-activity-reads.ts:27"
  - id: F003
    severity: note
    category: documentation-drift
    summary: "\"Opened\" means entering the activity, not moving between the list and a record"
    location: "page/src/data/use-activity-reads.ts:27"
---

# Review: code — slice 384

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 2, closed 0

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.1515 |

## Earlier findings

Round diff: e847b0ae178d3990e126a6b7af9e79f488a5fc9e..6ec91b6e15c18decb6988fb0571d0ae2ce847c1d.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | page/src/activity/ActivityPage.tsx:71 | "Mark N read" re-reads every open older page of the full list | open | judge | — |

## Findings

### [CONCERN] "Mark N read" re-reads every open older page of the full list
carried-from: 0

`onMarked` calls `activity.refetch()` on the "Everything" infinite query. In the installed TanStack Query 5.108.9, a plain refetch of an infinite query fetches every loaded page again (`infiniteQueryBehavior.ts:102-118`).

So if the PM has pressed "Show older" under "Everything" and then marks the answers read:
- All those pages are fetched again, one after another.
- Lines can shift under the reader, and the "Read at" time changes.
- The same list says "It is not read again while older lines are open" (`ActivityPart.tsx`), and design D6 says the same.

The unread list avoids this by calling `newest()`. The test at `page/src/activity/unread.test.tsx:81` ("reads both lists again") only covers the case with no older pages open.

Marking read changes nothing shown in "Everything", because a line carries no read state. To fix it, skip the refetch when `activity.older.open` is true, and add a test for that case. Task 11.2 says "both reads are made again", so update that wording to match.

Reviewer: sonnet-high

### [PASS] The menus comment now matches the refetch behaviour

The old comment said the menus were read once. The new one is right that showing the tab again re-reads them: `polling()` sets `refetchOnWindowFocus: true` and `staleTime: 0` (`page/src/data/polling.ts:14-15`), and the menus query keeps both.

It is also right about the timer. The `refetchInterval` override at `page/src/data/use-activity-reads.ts:45` returns `false` once the read has succeeded, and keeps the interval otherwise.

Reviewer: sonnet-high

### [NOTE] "Opened" means entering the activity, not moving between the list and a record

The query is enabled by `listed || (enabled && record !== null)` (`page/src/data/use-activity-reads.ts:44`). Going from the list to a record, or back, leaves that value `true`, so the menus are not read again. A reader could take "read when either is opened" to mean each of those moves reads them. No action is needed.

Reviewer: sonnet-high

### Run Digest

- Response length: 1238 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 7
- Tokens — prompt / cached / cache write / completion / reasoning: 89788 / 59593 / 30189 / 2344 / not computed
- Duration: 17.8 s
- Cost: $0.15
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
