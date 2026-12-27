---
docType: review
layer: project
reviewType: code
slice: activity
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
reviewedSha: d5b07064f33280672e8453287236c7331f029407
reviewedBlob: 279b0464027f68978efd69b18aa4dbeec0d67b6f
reviewedBlobCurrent: true
revision_number: 2
runId: run-20261227-p6-fcbb5745
squadronVersion: 0.26.5
findings:
  - id: F001
    severity: concern
    category: correctness
    summary: "\"Mark N read\" re-reads every open older page of the full list"
    location: "page/src/activity/ActivityPage.tsx:71"
---

# Review: code — slice 384

**Verdict:** CONCERNS
**Model:** sonnet-high-behavior
**Earlier findings:** carried 1, new 0, closed 0

No reviewer was called: the round changed no reviewable file.



## Earlier findings

Round diff: 6ec91b6e15c18decb6988fb0571d0ae2ce847c1d..d5b07064f33280672e8453287236c7331f029407.

| Id | Severity | Location | Title | Result | Decided by | Note |
|---|---|---|---|---|---|---|
| F001 | CONCERN | page/src/activity/ActivityPage.tsx:71 | "Mark N read" re-reads every open older page of the full list | open | byte_identical | the round changed no reviewable file |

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

### Run Digest

- Response length: 61 chars
- Response is newline-free: yes
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: not computed
- Tokens — prompt / cached / cache write / completion / reasoning: not computed / not computed / not computed / not computed / not computed
- Duration: not computed
- Cost: not reported
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
