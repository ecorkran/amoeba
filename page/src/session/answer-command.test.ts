import { expect, test } from "vitest";

import { answerCommand } from "./answer-command";
import cases from "./answer-command.cases.json";

// tests/test_page_vocabulary.py holds the hub's own command to the same cases.
test.each(cases)("the command for $run_id is the one the CLI prints", ({ command, ...question }) => {
  expect(answerCommand(question)).toBe(command);
});
