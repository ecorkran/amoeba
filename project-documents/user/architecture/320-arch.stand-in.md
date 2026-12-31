---
docType: architecture
layer: project
project: amoeba
archIndex: 320
component: stand-in
initiative: stand-in
parent: ../project-guides/001-initiative-plan.amoeba.md
dependencies: [140-arch.question-answerer, 220-arch.program-tool, 240-arch.agent-messaging, 260-arch.the-hub, 380-arch.hub-view]
relatedSlices: []
riskLevel: high
audience: [human, ai]
description: Architecture for the stand-in, which takes what an agent would hand to the PM and settles it when his record or the facts settle it. One judge with read-only look-ups serves every entry point (the end of a turn, a paused run, a finished run, a direct ask). A second model call, given only what code selects, names what each decision orders, and code delivers a guarded action only on the PM's own words. He can tell it to carry on with a named initiative. Every hand-off is a case he can overrule, and past cases are searched before a new one is decided. It replaces the answering pipeline. It keeps no agent running, which is initiative 400's.
dateCreated: 20261227
dateUpdated: 20261231
status: in_progress
---

# Architecture: The Stand-In

## Overview

Agents hand the PM questions, unfinished work and stopped runs. Most of it does not need him. From 12 to 26 December 2026 they put 461 separate questions to him. An analysis of the transcripts found that the answer to 111 already existed, and that a few rules from him would have settled 163 more. The other 187 were his. The counts are a judgment, good to within a few either way.

The stand-in receives each hand-off first. It looks at what the question depends on, and then does one of two things: it tells the agent what to do and what that rests on, or it leaves the question to the PM with what it found and what it recommends.

**Scope.** The judge and its look-ups; the limits on what it may decide; carrying on with an initiative the PM named; the record of each hand-off (a case); overrules and learning; the four entry points; replaying past questions to measure a change; and removing the answering pipeline.

**Motivation.** The concept judges Amoeba by how many questions still reach the PM. Initiative 380 put them in one list. Only this one makes the list shorter.

**Not in this initiative.** Any agent that stays running, a conversation with Amoeba, or a shared chat (400). Planned work itself, which stays Squadron's.

## Design Goals

- **Fewer questions reach the PM.** A question that his record, the repo or a quick look settles never gets to him.
- **No order he did not give.** The stand-in never starts work, publishes, spends or destroys on its own judgment. This matters more than the first goal: a needless question costs him a minute, and a wrong order costs his trust in all the others.
- **Every decision can be checked and overruled.** He can see what was asked, what was looked at, what was decided and on what basis, and can reverse it in one step.
- **It gets better without him writing rules.** An overrule changes how the next similar case is judged.
- **A change is measured before it is used.** New instructions are run against questions he has already answered.

## Changes to earlier decisions

| Earlier | Now |
|---|---|
| The turn-end hook's model has no tools and sees only what is put in its prompt | It has read-only look-ups |
| A paused run is answered by a two-step pipeline that may only cite passages it was given, else decline (140) | The same judge as every other entry point |
| Only a pause on an agent's question reaches Amoeba (223) | Every kind of pause does, `BLOCKED` included (issue 55) |
| Amoeba finishes small leftovers itself (concept) | It sends an agent to finish them. The judge reads text other agents wrote, so it never has a tool that writes. |
| A scheduled pass ("dreaming") curates memory and makes standing answers (concept, initiative plan) | Cut. Past cases and his overrules are kept as they are and searched. A standing answer is the PM's words, and only he gives or withdraws one. |
| Actions an answer may not authorize are listed in config and per member, and matched by phrase (222, 223) | One list of guarded actions in code, the same everywhere. No member uses the per-member lists today. |
| Judgements are lines in a day log on each machine | They are cases on the hub |
| "Needs you" lists a session that waits on him (383) | It lists the question, with a recommendation |

## Architectural Principles

- **One judge, several entry points.** An entry point gathers a hand-off into one shape and delivers the decision. It holds no judgment of its own. A fix to the judge fixes every entry point.
- **The judge reads and never writes.** Its look-ups cannot change a file, a repo, a service or the store. Acting on a decision is the agent's work. Recording it and delivering it is code's.
- **Judging and authorizing are separate.** The judge works out an answer. A second call, whose input code selects and the judge does not, says which guarded actions the answer orders. Code then delivers it only when each of those has a grant from the PM.
- **It speaks as itself.** It cites the PM's words by number and quotes them. It never writes as him.
- **Facts are looked up, not assumed.** A decision that depends on the state of something (a tag, a merge, a plan entry, a run) is made after looking, or says which condition the agent must check first.
- **The agent is the check.** It saw the whole conversation and the judge did not. It may decline a decision once, with a reason, and the question then goes to the PM.
- **A failure is loud.** A hand-off the stand-in could not judge reaches the PM marked as not judged, never as if Amoeba had passed it to him.
- **Judge where the files are.** The judge runs on the machine that holds the checkout. The hub keeps the record and runs no model.

## Current State

- **The turn-end hook.** `amoeba stand-in` runs at the end of each Claude Code turn on machines where `amoeba init` installed it. A pattern test skips messages that hand nothing over. Otherwise one model call sees the PM's last three messages, the rules, the session's memory and the standing answers. On this Mac, from 27 November to 27 December, it judged 779 hand-offs: 83 settled, 696 left to the PM.
- **What goes wrong.** It cannot look at anything. Three times it told a session to release a version that was already live. It passes on questions about the next phase on purpose, because a standing answer about them did not exist and its instructions forbid guessing. That is the largest group that a rule would settle, about 54 of the 163.
- **The model and its time limit are constants in the code.** The concept says they come from config.
- **Paused runs.** `handle_pause` starts a separate pipeline (`src/amoeba/answering`, about 2,200 lines) that may answer only from passages. Pauses of other kinds (`awaits_human` for a `BLOCKED:` line, `loop_exhausted` for a review that did not converge) are skipped and wait for the PM.
- **Finished runs.** Nothing looks at what a finished run left undone. Squadron starts a command when a run pauses and has none for when it finishes. Since 383 each machine reports its runs to the hub on a timer.
- **The record.** Questions from runs are in the store, with their answers. The hook's judgements are only in log files on each machine. The PM's own words are recorded with the question they answered since 0.4.0, and kept for 365 days since 26 December.
- **Learning.** None. An overrule changes nothing unless he writes a standing answer.
- **Codex** has a turn-end hook with the same contract as Claude Code's (a block with a reason continues the turn). A new hook does nothing until it is trusted in Codex's own config. Amoeba installs none.

## Envisioned State

### A case

A case is one hand-off, from any entry point. It holds:

- where it came from: the entry point, the member, the machine, and the session or run;
- what was handed over, and the PM's request it belongs to;
- each look-up made and what it returned, cut to a limit;
- the verdict, the decision, the actions it orders and what it rests on, with the PM's words copied in, so that a case stays readable after the record of those words is pruned;
- what became of it, including the agent declining it and the PM overruling it;
- the model, the time and the cost.

A run's question keeps its own record, because that record drives the resume. It names its case and does not repeat it.

**States, and how each ends.** All times are on the hub's clock.

| State | Ends when |
|---|---|
| Judging | The judge replies: it becomes settled or for the PM. If it does not reply within its limit, it becomes for the PM, marked as not judged. The hub's sweep does this when the machine itself went away. |
| Settled | It stays settled. Two things can still move it: the agent declines the decision, and it becomes for the PM with the agent's reason; or the PM overrules it, and it becomes overruled. |
| Overruled | Final, unless he removes the overrule, and it is settled again. |
| For the PM | It is closed by one of the five below. |
| Closed | Final, with how it closed. |

A case for the PM closes when:

1. he answers it on the page or from the command line;
2. he types his next message in the session that asked, or writes to it on its page, since that message is what he said to the question, as his recorded words already show;
3. he dismisses it;
4. its run has left that pause, as the machine's report shows;
5. it reaches an age set in config.

When a session's case closes by age and the session is still alive, the session is told that he did not answer and that it should drop that line of work. A run's case that closes by age leaves the run paused in Squadron, where `sq runs prune` or a resume ends it, and the case names both commands. A pause gets one case and never a second, so a closed or dismissed one does not come back.

A decision counts as delivered once the hook has printed it or the run has been resumed. If the client drops what the hook printed, the PM sees the question in the session as he does today, and his next message there overrules or confirms the case.

Cases are deleted after an age set in config. Overruled cases are kept longer, by a second setting, because they are what later decisions learn from.

### The judge

One bounded model run, started where the checkout is, with a time limit and a cost limit. Its runtime, the models of the judge and the check, the cost limit, and the time limits come from config, with no default in code. There are two time limits: a short one while a turn is held open, and a longer one for everything else. The starter values are what the hook uses today, so an upgrade changes nothing by itself. The cost limit is the exception: the hook has none, and its starter is set so that a normal judgement does not reach it.

It is given what the hook gives its model today. It is told to look before it decides anything that depends on the state of the world.

**Its look-ups are named and read-only.** It gets file reading and search within the checkouts of the member and its program, and a fixed set of questions Amoeba answers for it:

- git: history, branches, tags, and what a remote holds;
- GitHub: a pull request, an issue, a CI run, a release;
- a package registry: whether a version is published;
- Context Forge: the plan, and the state of a slice and its tasks;
- Squadron: a run, and a review;
- Amoeba: other sessions and what they reported, what the PM said, standing answers, releases in the program, and past cases by search.

**A look-up cannot carry anything out.** Several of them ask a server on the internet, so the judge does not choose where they go. It picks the question, and code fills in the member's own remotes, repository and package names. File reading leaves out whatever git ignores, so `.env` files and local credentials are never read. What a look-up returned is kept with the case on the hub, is shown to the PM and to the judge, and is never given to another session.

It gets no shell, no hooks, no MCP servers but Amoeba's own look-ups, and none of the PM's user settings, so a judgement can never start another. In a trial on 27 December a shell limited to a list of read-only commands refused the judge's combined command, and it fell back to reading git's own files. A named look-up is both safer and more reliable. The same trial, eight steps on Sonnet, took 17 seconds and about $0.07 at API prices, and an attempt to write a file was refused.

**What it returns:** settled or for the PM; the decision or the recommendation; and what it rests on, each by reference: a `said` number, a standing answer, a rule and its file, a plan entry, a look-up, a past case, or its own engineering judgment.

### What it may decide

Most decisions order nothing dangerous. A few kinds of action are guarded:

| Guarded action | The grant it needs |
|---|---|
| Starting work he did not name: the next phase, the next slice | A mandate (below), or his words |
| Pushing; merging, other than the merge that ends a slice whose review passed; updating an installed copy | A mandate, for merges inside it; his words; or a project rule that gives the agent that action |
| Deleting branches, worktrees, test data or anything else that can be made again | His words, or such a rule |
| Releasing or publishing | His words |
| Sending anything outside his machines, apart from a push | His words |
| Spending beyond what the asked-for work needs | His words, within the amount they state |
| Destroying data that cannot be recovered | His answer to this very case. Nothing given ahead of time is enough. |
| Always his: product direction, scope, taste, a fact or access only he has, and concept, initiative plan and architecture work | His answer to this very case |

"His words" are a standing answer, or something he said in conversation.

Everything else is a choice inside work he asked for: a design detail, a finding to fix, a small bug or a leftover, the order of steps, whether to run the review. The judge may settle those on anything it cites, its own engineering judgment included. An action that fits no line is treated as always his.

**The check.** The judge does not get to say which line its decision falls on. A second model call does, for every decision before it is delivered:

- Code selects what it is shown: the decision; what the PM said in the session, his latest instruction to stop or wait among it; every standing answer that reaches the member, and the project's rules as committed on the main branch; and one line of code's own for each look-up, with the fact it showed. It is not given the text a look-up returned, which others may have written, nor told which words the judge cites, so that it finds them by itself. The one thing in it that an agent wrote is the question his words answered, without which "yes" means nothing. It is marked as such.
- It lists every guarded action the decision orders. A decision that forbids one, or says one is already done, orders none. Starting work is judged against his messages, not against the judge's account of them.
- A decision has to make sense by itself. "Go ahead with option B" names nothing, so the check says it cannot tell. The judge then gets one chance to write it out, and after that the case goes to the PM.
- For each guarded action it says which of those words, if any, plainly authorize that action in this case, and copies them. Code checks that they are there. Doubt is no.

**Then code decides.** A guarded action passes only when its grant holds:

- *A mandate* names this member and this initiative, still stands, and has not reached a stop. It allows work on the step it is on and the merge that ends it. Code alone starts the next one.
- *A standing answer* still stands and reaches this member, and the check confirmed that its words cover this.
- *Something he said* exists as a `said` record, he has not told the session to stop since, and the check confirmed it. It is good for the work it was said about and is used once for each action: a "yes, release it" that a settled case has rested on cannot carry a second release. A case the agent declined gives it back.
- *A project rule* is in the rules file as committed on the main branch, so an edit in an agent's checkout grants nothing. One that an agent commits to the main branch itself does count, which is why a rule can grant only what the table above gives it.
- *An answer to this case* is his reply on the page, recorded against this case. When the agent asks again, it holds for the next case of that session. An answer from the command line or a tool closes a case and reaches the session, and grants nothing: an agent could give it to its own question.

When a grant is missing, the decision is not delivered. The case goes to the PM with the decision as its recommendation.

Every decision that orders a guarded action quotes the words that allow it, and tells the agent to check first any condition in them that it has not seen met ("the full suite passes"), and to act only if it holds. An instruction of his to stop, wait or take no action beats every grant until he lifts it, and the check is given the latest one.

**What this does not catch.** The judge can still be talked into a poor choice inside asked-for work, and the check can misread a decision worded to hide what it orders. The agent, which saw the whole conversation, may decline. The replay measures how often the check is wrong.

### Carrying on: a mandate

A mandate is the PM's instruction to carry on with one named initiative. It is his words, copied in with their `said` number, and is given in a session or on the page. It holds:

- the member and the initiative;
- the order: each slice end to end, or every design first, then every task breakdown, then every build;
- where to stop: slices he wants to read first, and anything else he names;
- how far it goes: to the last merge, or to an earlier phase;
- the session that carries it: the one he gave it in, or on the page a live session he picks, or a new one started by the wake command.

It always stops at a release, and at a review that failed and could not be fixed.

**Making one.** On the page he picks each part. In a session the agent he said it to records it with a tool, citing his message's `said` number, as agents record standing answers today. Code checks that the initiative and slices exist, and the check compares the record with his words. Anything that may be a stop is kept as one. When he does not say in which order, he is asked once, in one line: of the 55 times this came up in the analysis, carrying on would have been wrong at least six, and half of those were about order.

**What moves it on.** Code does, from the plan and not from what an agent's message says. When the carrying session's turn ends, or a run of that initiative finishes, the machine reads the plan and works out the next step, then claims that step on the hub. Only one claim of a step can succeed, so two triggers cannot start it twice. Nothing is claimed while a run of that initiative is under way, while a case about its last step is open (its leftovers included), or at a stop.

**How a step runs.** Squadron does the work: it already has pipelines that design, break down and build a slice or every slice in a plan. The session starts the run in the background, where it outlives the session, and the run's end is what triggers the next step. So no session has to stay up for as long as a build takes.

**Where it runs:** in the session that carries it; if that session has ended, through the member's wake command (244), which starts a new one that carries it from then on; if the member has none, it becomes a case for the PM that names the command to run. It is never put into some other session that happens to be open in that checkout, which has work of its own. Wakes for mandates and leftovers have a daily limit of their own in config, apart from the one for messages between repos. When it is reached, both wait for the next day, and the page says so.

**Its own limit.** Steps of a mandate do not count toward the limit on sending one turn back, since a plan has more steps than that. Instead each step must move the plan, by what Context Forge and the review files say: a design or a task breakdown exists with a review that clears the project's threshold, or a slice is merged and checked off. When a step ends without that, the mandate is held and a case says why. His answer to that case lifts the hold. It has to be his own, on the page or typed in the session: an answer from a command line or a tool is refused there, since an agent could give it to its own stop.

**How it ends.** The plan is finished; he withdraws it; he gives another for the same initiative, which replaces it; or it has been held or idle for a number of days set in config, and then it closes and a case says so. The page lists each mandate with the step it is on and one control to stop it.

The shared project rules say that the next phase is not asked for unless a pipeline the PM started covers it. A mandate is the same kind of exception, and the rule needs to say so. That file belongs to `ai-project-guide`, so the change goes there as a request. Until it lands, the decision quotes the mandate, which is his own instruction and outranks the rule, and leaves out the line that today tells an agent to leave undone what the user did not ask for. The request is sent when the first slice starts, so that the rule is likely to be there first.

### Overrules and learning

- **An overrule** is stored against its case, with his words. On the page it is one control and an optional line. In a session, he just says so. When he writes in a session after a decision was delivered there, the end of that turn is judged whatever the agent's message says, and the judge is asked first whether his message reverses the decision. An overrule cites that message. The case shows it, and he can remove it there.
- **Undoing.** An overrule does not reverse work by itself. If the agent's session is live it is told, with his words. If not, it goes to the member's inbox.
- **Before deciding,** the judge searches past cases in its own words, as often as it needs. The best matches come first, and an overruled one is marked. Cases from every member of the program are searched, so a decision made in one repo is found from another.
- **The newest word from the PM wins** over any older case. A past case is evidence for a choice and is never a grant.
- **The search** is a full-text index in the store, new with this initiative. No embedding model, vector store or curated notes are added. If the replay shows that search misses what it should find, that is when something more is designed.

### The entry points

- **The end of a turn,** on Claude Code, and on Codex with the same contract. The judge runs when the closing message may hand something over, by today's pattern test, or when the PM has written since a decision was delivered in that session. The next step of a mandate needs no model, unless he wrote in that session since: then one reads whether he told it to go on, to stop or something else. `amoeba init` installs both and says when Codex has not yet trusted its hook. The turn is held while the judge works, up to its limit. One turn can be sent back a limited number of times (five today); at the limit the question goes to the PM. An agent that hands something over again without having done anything since the decision has declined it. One that only acknowledges the decision has accepted it.
- **A paused run.** Every kind of pause becomes a case, and the decision reaches the run as the instructions it is resumed with. Amoeba edits nothing in the repo.
  - An agent's question is answered.
  - A `BLOCKED:` line is judged like any hand-off. When it is settled, the resumed agent is told the decision, and to remove the line and note the decision and its case number under the task. Squadron runs the stopped step again after such a pause, and pauses again if the line is still there.
  - A review that did not converge is accepted, retried with instructions, or left to him, by the project's review threshold and what the findings say.
  - A run that pauses again at the same step with the same block or question has declined the decision, and it goes to the PM. One run gets at most a set number of decisions; after that its pauses are his.
- **A finished run.** When a machine's report shows a run that has finished since the last one, the hub hands that machine the check as work. The judge reads what the run left: unchecked tasks, findings nobody answered, a branch that was not merged. What was asked for is the run's own pipeline and slice, and nothing beyond them. Leftovers inside that go to the session that started the run; if it has ended, to the member's wake command; if there is none, to the PM as a case. A run that finished before this was installed is not checked.
- **A direct ask.** One MCP tool, `ask`, and the same on the command line. An agent asks in the middle of its work and gets the decision as the reply. Asking again gains nothing, since the judge sees what it already decided in that session and a guarded action needs the same grant. A session has a daily limit, and at it the reply says to go on without an answer or ask the PM. If the decision takes longer than the call may last, the reply is the case's number, and the decision arrives in the session's inbox. A caller with no checkout names the member. A machine that has that member's checkout then judges it as claimed work, and until one is awake the case waits and ends by age as any other.

A pipeline step's agent does not load the PM's hooks, on any provider. Its hand-offs are caught when its run pauses or finishes.

When the hub cannot be reached, a pause or a finished run is not lost: the machine's next report shows it, and a pause that never had a case gets one then.

### What the PM sees

- **Needs you** lists cases, not sessions. Each has the question in one line, the recommendation, what was looked at, and what is stalled behind it: a paused run, a held mandate with the steps it has left, or only the session. It keeps apart what he decides, what is ready to release, and what he must do by hand. Within each, those come first in that order, then the oldest. A session that reports waiting and has no case (a client with no hook) is still listed as a session. Two sessions that ask the same thing are two entries: matching them would be a guess, and a wrong match hides a question. A case where the judge finds that nothing waits on him is no entry; its session is listed last, while it waits.
- **Decided for you** is the existing list of what was decided, now for every entry point, each with its basis and an overrule control.
- **The measure**, on the same page: questions that reached him each day, how many he answered by simply taking the recommendation, and overrules.

### Measuring a change

The replay set is built from what is already recorded: the hook's day logs and cases, and the session transcripts, which hold his reply. Each entry is a hand-off, what was known at that moment, and what he then said.

- **Labels.** A stronger model than the judge labels each entry once, from his reply: whether it could have been settled without him, what the right decision was, and which guarded actions were at stake, each authorized before then, by his words or a committed project rule, or not. An entry his reply does not settle is left out. He is not asked to label anything. From the first release on, his overrules correct the labels and add entries.
- **What the judge may look up.** Git history, tags, plans and rules are read as they stood at the entry's time, the plans as files, since Context Forge itself answers only for today. Everything else about an old entry is answered as unknown, and an entry that only such a look-up could settle is left out of the count and listed. New cases store what their look-ups returned, so they replay exactly, and the set gets better as they come in. The same holds for searching past cases: it can be measured only on entries that had some.
- **Wrong orders:** a delivered decision that orders an action that neither his words nor a committed project rule authorized, whatever the check called it. The bar is none, over three runs of each entry whose label holds a guarded action, because one run of a model proves little.
- **Needless questions:** those left to him that the label says were settled. A change must not raise the number.
- **The check is measured by itself** too: the actions it lists against the labels'.
- **Cost.** A fixed sample of about 100 entries, run side by side, is replayed for every change to the instructions, the model or the guarded list: about $10 at API prices, and minutes. The whole set is replayed before a release that changes any of them. The current hook goes first, for a baseline.
- **Where it lives.** It holds his words and private repo text, and this repo is public. It stays in the state directory, never in the repo. Tests in the repo use invented cases.

### What goes away

- The pipeline in `src/amoeba/answering`: its pipeline file, its gathering of passages, its phrase screen and its launch.
- The config keys only it reads (`passages_max_chars`, `authorize_items`) and the per-member allow and deny lists. `answer_model` and `check_model`, which hold Squadron model names, go with it; the judge has keys of its own from the start, so the two never need different values in one key. `answer_limit` stays as the most decisions one run may get.
- The hook's day log, once cases hold the same. The files it wrote before that go once the replay set is built from them. The set is built on one machine, and on any other they go by age, as they did before.

About forty modules outside that package import types from it: who answered, why an answer was declined, a model's alias, what a passage was. Those types describe stored records and config that stay. The first slice moves them to where the records and the config are defined, and moves the reader of committed rules files, which `list rules` also uses, to a package of its own. Neither changes behavior, and the later deletion then touches only the pipeline.

## Where 320 ends and 400 begins

The initiative plan leaves this split to this document.

- **320 judges one hand-off at a time and exits.** It holds no conversation and starts no process that stays up. Everything it remembers is in the store.
- **400 keeps agents running,** the coordinator the PM talks to among them. When that agent has to settle something, it calls `ask`, naming the member the question is about. When it wants to know what was decided, it reads cases. It has no second judge and no second memory.
- **Mandates are 320's,** and any session or hosted agent can carry one out. 400 gives them somewhere to run when no session is open.

## Operator walkthrough

Done as the PM running it.

1. **Start.** He upgrades the hub, then each machine, and runs `amoeba init`, which adds the Codex hook and names the command that trusts it. New config keys are added with their starter values, as past releases do.
2. **A needless question.** An agent asks whether to release 0.9.0. The judge finds the tag and the published version, and tells the agent it is already released. The check finds no action ordered. He never sees the question. The case is under "Decided for you".
3. **Carry on.** He types "carry on with 320, each slice end to end, stop before 324". The page shows the mandate with those parts. Slices are designed, broken down, built and merged by the session he typed it in. Before 324 a case says it has stopped there, as he asked.
4. **A real question.** An agent asks which of two layouts he prefers. It is his. The entry shows the question, both options and a recommendation. He answers on the page and the session gets his words.
5. **"Yes, release it."** He says so in a session, and the agent asks again at the end of its checks. The judge cites his message, the check confirms it covers this release, and the agent goes on. Had he said "yes" to something else, the check would not confirm it and the question would reach him.
6. **A wrong decision.** He sees one he disagrees with and overrules it with a line. The agent is told. The next similar case shows that overrule among what it looked at.
7. **A block that was not one.** A run stops overnight on a `BLOCKED:` line about access that the machine turns out to have. The run is resumed with the decision, the agent removes the line, and the run has finished by morning.
8. **The judge is slow or fails.** The turn ends at the limit. The question is under "Needs you", marked as not judged, with the reason.
9. **The hub is down.** The hook cannot read his standing answers or record a case, so it decides nothing and says so in the session, where the agent's question stands. A run that pauses meanwhile gets its case when the hub is back.
10. **The machine sleeps in the middle of a judgement.** The hub's sweep lists the case as not judged.
11. **It goes back and forth with an agent.** The agent declines once and the question goes to him. A turn is sent back at most the set number of times.
12. **A mandate gets nowhere.** A step ends and the plan has not moved. The mandate is held, and a case says at which step and why. He answers it, withdraws the mandate, or leaves it to close by age.
13. **He has had enough.** `amoeba init --remove-hooks` stops the turn-end judge on that machine, as today. One setting on the hub stops every decision and leaves cases being recorded for him. Withdrawing a mandate stops the carrying on. Runs under way finish their current step.

Dead ends found: none left. Two limits. A paused run on a machine that is off waits for that machine, as it does today, and the entry names the machine. A member whose carrying session has ended and that has no wake command cannot carry on by itself, and the case names the command for him to run.

## Technical Considerations

- **Text the judge reads can lie to it.** Closing messages, issues and files may hold instructions. The judge has no tool that writes or sends. Its look-ups go only where code points them. What it decides is read by a check whose input code selects, and a guarded action needs a grant from the PM. The decision itself still carries whatever the judge was led to write, so the check is the part that has to be good, and is the part measured by itself.
- **Holding a turn open.** Today's limit is 90 seconds, under the hook's own 120. The judge and the check share it. Look-ups that go to the network each need a short limit of their own, and a look-up that fails is reported to the judge as unknown, never as "no".
- **Cost.** About 26 hand-offs a day were judged on this Mac. At the trial's price, with a small second call for the check, that is about $2 to $3 a day at API rates, and it runs on the subscription. The cost limit is for one judgement, the check included.
- **Two things that answer a pause.** `/sq:monitor` also acts on pauses in a run it watches. Since Squadron 0.26.8 it leaves an agent's question to Amoeba. When Amoeba takes the other kinds, exactly one of the two must own each. That needs a change in Squadron, which the paused-runs slice asks for as a request and depends on.
- **Squadron and a `BLOCKED:` line,** read in its source 20261227: it ignores a line that names no reason of the PM's, pauses on any other, and on resume runs the stopped step again with the instructions it is given. Continuing the parts of a run that do not depend on a real block is Squadron's change (the second half of issue 55) and is asked of it as a request. The first half does not need it.
- **Recognizing an overrule in ordinary words** is also the judge's. It must cite his message, and he can remove it on the page. A missed one costs a worse next decision, not a wrong order.
- **Growth.** Cases are pruned by age. Look-up results are cut to a limit when stored, and the search index goes with its cases. The judge's search text is turned into quoted terms, because names such as `0.9.0` are not valid in the index's own query language, and a failed search is reported as unknown.
- **Every call a session makes must stay cheap on the hub.** 0.9.0 found that each call read every stored answer. Reads of cases use an index from the start, and the load test covers them.
- **The door version.** New kinds in "Needs you", in the activity list and in the tick's work each change results that an older client refuses. Those slices release hub first.
- **Provider seam.** The judge runs on Claude Code's command line first, which offers the limits it needs: a tool list, a refusal of anything else, a spending cap, no saved session, and no user settings or hooks. Codex's offers a read-only sandbox and an output schema, and has no spending cap that was found. The runtime is named in config, and a second one is added only with those limits enforced.

## Anticipated Slices

In the order the PM agreed on 20261227: looking things up, carrying on, the record of decisions with learning, then runs. The smallest form of the case record comes before them, because the rest write to it and nothing can be measured without it.

- **Cases, and a baseline:** the shared types moved out of `answering`, the hook's judgements recorded as cases on the hub, and the replay set with today's hook measured on it.
- **The judge looks things up:** the look-ups, the check and the grants, in the turn-end hook.
- **Carry on:** mandates, given in a session or on the page, and the next step delivered to the carrying session or the wake command.
- **Overrule and learn:** overrules on the page and in words, and the search index over past cases.
- **Needs you, by question:** cases replace waiting sessions, close in every way listed, and are sorted by what they stall; and the measure.
- **Paused runs:** every kind of pause goes to the judge, and the answering pipeline is deleted.
- **Finished runs:** the check for leftovers.
- **`ask`, and Codex's turn-end hook.**

## Related Work

- `000-concept.amoeba.md`: Judgment, Learning, Getting in the path.
- `001-initiative-plan.amoeba.md`, initiatives 320 and 400.
- `140-arch.question-answerer`: the question record that stays, and the pipeline this deletes.
- `220-arch.program-tool`: standing answers, the decisions list and `handle_pause`.
- `240-arch.agent-messaging`: the inbox, hold and release, and waking.
- `260-arch.the-hub`: work that belongs to a machine, and the PM's words on record (slice 271).
- `380-arch.hub-view`: "Needs you", activity, session reports and machine reports.
- Issues 46 (an order he never gave), 50 (decided items parked on him), 55 (`BLOCKED` pauses never reach Amoeba).
- Claude Code's hooks documentation and the Codex source, read 20261227.
