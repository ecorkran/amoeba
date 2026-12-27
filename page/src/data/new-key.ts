const BYTES = 16;
/** Where RFC 9562 puts the version and the variant of a UUID. */
const VERSION_BYTE = 6;
const VARIANT_BYTE = 8;

/**
 * A random UUID. `crypto.randomUUID` is there only on https and on this machine, and a hub
 * may serve the page over plain http; `getRandomValues` is there on every page.
 */
export function newKey(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(BYTES));
  const hex = Array.from(bytes, (byte, place) => {
    const value = place === VERSION_BYTE ? (byte & 0x0f) | 0x40 : place === VARIANT_BYTE ? (byte & 0x3f) | 0x80 : byte;
    return value.toString(16).padStart(2, "0");
  }).join("");
  return hex.replace(/^(.{8})(.{4})(.{4})(.{4})(.{12})$/, "$1-$2-$3-$4-$5");
}
