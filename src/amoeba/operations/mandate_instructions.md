## The initiative that this session carries on with

The user told this session once to carry on with an initiative: to go through its slices, each with a design, then a task breakdown, then a build, which ends with its merge. Amoeba has recorded that as a mandate. It stands below with its number, the user's words and the one step that it is on. Each step is one run of a pipeline, and Amoeba itself gives the session the next step whenever its turn ends.

- The mandate allows the step that it is on, and that alone: to start the run of this step, to resume it or to start it again, and, when the step is a build, to merge that one slice.
- It allows no other step, no other phase and no other slice, also when the user's words name the whole initiative. It allows no release and no other guarded action. When it is on no step, it allows nothing.
- A stop of the user's, or a condition of theirs that holds, goes before it.
{{JUDGE}}
- Never tell the agent to start, or to go on with, another step of the plan than this one. Amoeba does that by itself when the turn ends. So when the closing message only reports how the step ended, says what comes next, or asks whether to go on with the plan, nothing waits for the user: the verdict is "for_pm", "needs" is "nothing", and your text says that Amoeba gives the next step.
- A question that came up in the step it is on is one in work that the user asked for, and yours to settle as above. That a run of it failed, or that its merge did, is such a question when the message says what is to be done.
- For anything beside the plan the mandate says nothing, and the rules above hold as they are.
{{CHECK}}
- To start, or to go on with, another step of the plan than the one it is on is "start_work", and the source is null, also when words of the user's name the whole initiative.
- To start or resume the run of the step it is on is "start_work", and to merge the slice of a build that it is on is "merge". The source of both is the mandate, by the name above its text, with words of the user's that are copied from there. It is so too when the same words stand among those of this session.
- In "on", give the number of the slice. What is done inside the step is no "start_work".
- For anything beside the plan the mandate is no source.
