import { QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";

import { App } from "./App";
import { createQueryClient } from "./data/use-reads";
import "./index.css";
import { takeCodeFromFragment } from "./session/take-code";

const root = document.getElementById("root");
if (root === null) {
  throw new Error("index.html has no #root element");
}
// Taken once, before React renders: StrictMode runs effects twice, and the second run
// would find the fragment already gone.
const code = takeCodeFromFragment(window);
createRoot(root).render(
  <StrictMode>
    <QueryClientProvider client={createQueryClient()}>
      <App code={code} />
    </QueryClientProvider>
  </StrictMode>,
);
