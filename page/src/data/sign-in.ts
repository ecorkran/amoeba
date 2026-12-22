import { SIGN_IN_PATH } from "./constants";
import { post } from "./post";

/** What the sign-in came to. */
export type SignInOutcome =
  | { kind: "signed_in" }
  | { kind: "refused"; code: string; message: string }
  | { kind: "no_answer"; reason: string };

/** Post a code to `/view/sign-in`. The hub answers with the cookie, which the page never sees. */
export async function postSignIn(code: string): Promise<SignInOutcome> {
  const outcome = await post(SIGN_IN_PATH, { code });
  if (outcome.kind === "done") return { kind: "signed_in" };
  if (outcome.kind === "refused") {
    return { kind: "refused", code: outcome.code, message: outcome.message };
  }
  return outcome;
}
