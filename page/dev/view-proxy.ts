import type { ProxyOptions } from "vite";

/** The variable that names the `amoeba view` the page is developed against. */
export const VIEW_URL_VARIABLE = "AMOEBA_VIEW_URL";

/**
 * The routes `pnpm dev` passes to a running `amoeba view`, or its hub. `Host` is
 * rewritten by `changeOrigin` and `Origin` by hand, so the hub's own-page check stays on.
 *
 * @throws {Error} when `AMOEBA_VIEW_URL` is not set to an address.
 */
export function viewProxy(env: Record<string, string | undefined>): Record<string, ProxyOptions> {
  const address = env[VIEW_URL_VARIABLE];
  if (address === undefined || address === "") {
    throw new Error(
      `${VIEW_URL_VARIABLE} is not set. Run \`amoeba view --no-open\` (or use a hub), ` +
        `then start the page with ${VIEW_URL_VARIABLE}=<its address, such as http://127.0.0.1:PORT> pnpm dev. ` +
        "For the page with no Amoeba running, use pnpm dev:fixtures.",
    );
  }
  const origin = new URL(address).origin;
  const options: ProxyOptions = {
    target: origin,
    changeOrigin: true,
    // A hub's certificate is its own; the browser tests and the walkthrough pin it.
    secure: false,
    configure: (proxy) => {
      proxy.on("proxyReq", (proxyRequest) => {
        proxyRequest.setHeader("Origin", origin);
      });
    },
  };
  return { "/view/sign-in": options, "/view/call/": options };
}
