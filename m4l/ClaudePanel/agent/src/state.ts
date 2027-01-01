import { KEY_HELP, type Config } from "./config";
import type { KeySource } from "./keys";

export interface StateEvent {
  type: "state";
  status: string;
  model: string;
  effort: string;
  tools: number;
  keySource: KeySource;
  /** The Keychain holds a key (it may be shadowed by the environment variable). */
  keyStored: boolean;
  /** false: this run must not change the Keychain item (development run on the default item). */
  keyWritable: boolean;
  bridge: "ok" | "down";
  busy: boolean;
  confirmAllWrites: boolean;
  /** The terminal command that stores a key. */
  keyHelp: string;
  build: string;
  /** The commit the running agent was built from (build.mjs). */
  commit: string;
}

/** The state event never carries the key, only where it came from. */
export function stateEvent(
  cfg: Config,
  key: { source: KeySource; stored: boolean; writable: boolean },
  s: { status: string; tools: number; bridge: "ok" | "down"; busy: boolean; confirmAllWrites: boolean },
): StateEvent {
  return {
    type: "state",
    status: s.status,
    model: cfg.model,
    effort: cfg.effort,
    tools: s.tools,
    keySource: key.source,
    keyStored: key.stored,
    keyWritable: key.writable,
    keyHelp: KEY_HELP,
    bridge: s.bridge,
    busy: s.busy,
    confirmAllWrites: s.confirmAllWrites,
    build: __BUILD__,
    commit: __COMMIT__,
  };
}
