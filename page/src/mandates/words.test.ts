import { expect, test } from "vitest";
import { z } from "zod";

import { StepPhase, WorkOrder } from "../data/constants";
import sentences from "./sentences.json";
import { partsWords, sentenceOf } from "./words";

/** `tests/test_page_vocabulary.py` holds the hub to the same file. */
const casesSchema = z.array(
  z.object({
    parts: z.object({
      initiative: z.number(),
      order: z.enum(WorkOrder),
      through: z.enum(StepPhase),
      last_slice: z.number().nullable(),
      stops: z.array(z.object({ slice: z.number(), phase: z.enum(StepPhase), passed: z.boolean() })),
    }),
    sentence: z.string(),
    line: z.string(),
  }),
);

test.each(casesSchema.parse(sentences))("$sentence", ({ parts, sentence, line }) => {
  expect(sentenceOf(parts)).toBe(sentence);
  expect(partsWords(parts)).toBe(line);
});
