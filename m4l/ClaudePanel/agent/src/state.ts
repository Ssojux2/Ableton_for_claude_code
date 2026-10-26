import { KEY_HELP, type Config } from "./config";

export interface StateEvent {
  type: "state";
  status: string;
  model: string;
  effort: string;
  tools: number;
  keySource: Config["keySource"];
  bridge: "ok" | "down";
  busy: boolean;
  confirmAllWrites: boolean;
  keyHelp?: string;
  build: string;
}

/** The state event never carries the key, only where it came from. */
export function stateEvent(cfg: Config, s: { status: string; tools: number; bridge: "ok" | "down"; busy: boolean; confirmAllWrites: boolean }): StateEvent {
  const ev: StateEvent = {
    type: "state",
    status: s.status,
    model: cfg.model,
    effort: cfg.effort,
    tools: s.tools,
    keySource: cfg.keySource,
    bridge: s.bridge,
    busy: s.busy,
    confirmAllWrites: s.confirmAllWrites,
    build: __BUILD__,
  };
  if (cfg.keySource === "missing") ev.keyHelp = KEY_HELP;
  return ev;
}
