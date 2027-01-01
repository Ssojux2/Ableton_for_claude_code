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

/** Connection to the MCP server. */
export type Phase = "connecting" | "ready" | "down";

export interface DeviceInput {
  nodeOk: boolean;
  /** An API key was found. */
  hasKey: boolean;
  phase: Phase;
  /** Live answers the MCP server. Known while the phase is "ready". */
  bridge: "ok" | "down";
  /** An update is running. */
  updating: boolean;
  /** A turn is running. */
  busy: boolean;
  model: string;
  effort: string;
  /** Known while the phase is "ready". */
  tools: number;
  /** Extra words for the end of the detail line ("compaction off", "dropped <tool>"). */
  notice: string;
}

export interface DeviceState {
  /** Colour of the dot: the patch has one `sel` entry per id (m4l/spec/claude_panel.py DOT). */
  state: "ready" | "busy" | "wait" | "error";
  label: string;
  /** Never empty: the patch prepends `set` to it. At most DETAIL_MAX characters. */
  detail: string;
}

/** The detail line is 268 px wide and does not scroll; a character takes about 4.7 px. */
export const DETAIL_MAX = 52;

/** What the device view shows. When several states apply, the first match wins. */
export function deviceState(i: DeviceInput): DeviceState {
  const parts = [i.model, i.effort];
  if (i.phase === "ready") {
    parts.push(`${i.tools} tools`);
    if (i.notice) parts.push(i.notice);
  }
  const line = parts.join(" · ");
  const detail = line.length > DETAIL_MAX ? `${line.slice(0, DETAIL_MAX - 1).trimEnd()}…` : line;
  const show = (state: DeviceState["state"], label: string): DeviceState => ({ state, label, detail });
  if (!i.nodeOk) return show("error", "Node too old");
  if (!i.hasKey) return show("error", "No API key");
  if (i.phase === "down") return show("error", "MCP server down");
  if (i.phase === "ready" && i.bridge === "down") return show("error", "Live bridge down");
  if (i.updating) return show("busy", "Updating…");
  if (i.busy) return show("busy", "Working…");
  if (i.phase === "connecting") return show("wait", "Connecting…");
  return show("ready", "Ready");
}

/** Max treats commas, semicolons and `$` as syntax: keep the words sent to the patch plain. */
export function maxWords(text: string): string[] {
  return text
    .replace(/[,;$\\{}"]/g, " ")
    .split(/\s+/)
    .filter(Boolean);
}
