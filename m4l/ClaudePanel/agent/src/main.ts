// node.script entry point of the Claude Panel device (docs/design/phase-5.md 4).
// Inside Max: `node.script agent.js`. Outside Max: `node dist/agent.js` (max-api is stubbed).
import Anthropic from "@anthropic-ai/sdk";
import { execFile } from "node:child_process";
import { homedir, userInfo } from "node:os";
import html from "../../ui/index.html";
import { Agent, type AgentEvent, type HistoryItem, type ImageInput, type StreamLike, type SubmitMode } from "./agent";
import { NO_KEY, SwappableClient } from "./apiClient";
import { Clipboard } from "./clipboard";
import { describeConfig, loadConfig } from "./config";
import { isDefaultTarget, keychainTarget, SecurityKeychain } from "./keychain";
import { handleKeyMessage, KeyStore } from "./keys";
import { errorMessage, FileLogger, redact, type Logger } from "./log";
import { McpBridge } from "./mcp";
import { checkHealth, ensureMcpServer, mcpUrl, readToken, spawnedServerAlive, stopSpawnedServer } from "./serverLauncher";
import { deviceState, maxWords, stateEvent, type Phase } from "./state";
import { HttpUi, type UiMessage } from "./ui";
import {
  childEnv,
  failedDevice,
  findTools,
  killActive,
  PHASE_DEVICE,
  PHASE_TEXT,
  readHandoff,
  RERUN_DEV,
  RESTART_FAILED,
  RESTARTING,
  RESTARTING_DEVICE,
  runUpdate,
  spawnRun,
  UPDATING,
  writeHandoff,
  type Outcome,
  type Run,
  type UpdateEvent,
} from "./update";

interface MaxApi {
  post(...args: unknown[]): void;
  outlet(...args: unknown[]): unknown;
  addHandler(name: string, fn: (...args: unknown[]) => unknown): void;
}

function loadMaxApi(): { api: MaxApi; stub: boolean } {
  try {
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    return { api: require("max-api") as MaxApi, stub: false };
  } catch {
    const api: MaxApi = {
      post: (...a) => console.log("[max post]", ...a),
      outlet: (...a) => console.log("[max outlet]", ...a),
      addHandler: () => {},
    };
    return { api, stub: true };
  }
}

async function main(): Promise<void> {
  const { api: max, stub } = loadMaxApi();
  max.post(`ClaudePanel node ${process.version}`);

  const cfg = await loadConfig({ bundleDir: __dirname });
  const target = keychainTarget(process.env, userInfo().username);
  // A development run never changes the user's real Keychain item: that happens only inside Max.
  const writable = !(stub && isDefaultTarget(target));
  const keys = new KeyStore({ env: process.env, confDir: cfg.confDir, keychain: new SecurityKeychain(target), writable });
  await keys.reload();
  const log: Logger = new FileLogger(cfg.logDir, keys.secrets, stub ? (line) => process.stderr.write(line + "\n") : null);
  log.info(`start build ${__BUILD__} node ${process.version} ${describeConfig(cfg, keys.source)}${stub ? " (max-api stub)" : ""}`);

  const nodeMajor = Number.parseInt(process.versions.node, 10);
  const nodeOk = nodeMajor >= 18 && typeof fetch === "function";

  // ------------------------------------------------------------------ state
  let phase: Phase = "connecting";
  let toolCount = 0;
  /** What the agent had to leave out ("compaction off", "dropped <tool>"). Cleared by the next connect. */
  let notice = "";
  let bridge: "ok" | "down" = "down";
  let confirmAllWrites = false;
  let agent: Agent | null = null;
  let clearedPending = false;
  /** The last turn ended with a 401: read the key sources again before the next message. */
  let reloadOnSubmit = false;
  /** An update is running, up to the end of the wait for the restart. No turn starts meanwhile. */
  let updating = false;
  /** The update box of the chat window, sent again to a page that connects later. */
  let updateView: UpdateEvent | null = null;
  let closing = false;
  /** Everything shutdown() would wait for is done: end at once, before the patch sends `script start`. */
  let fastExit = false;

  const ui = new HttpUi({ html, log, clipboard: new Clipboard() });
  const { url } = await ui.start();

  /** The page's status text. It tests for a leading "ready". */
  const statusText = () => {
    const mcp = phase === "ready" ? `ready ${toolCount} tools${notice && ` ${notice}`}` : phase === "down" ? "mcp down" : "connecting";
    return `${mcp} ${cfg.model} ${cfg.effort} key ${keys.source}${nodeOk ? "" : " node too old"}`;
  };
  const currentState = () =>
    stateEvent(
      cfg,
      { source: keys.source, stored: keys.stored, writable: keys.writable },
      { status: statusText(), tools: toolCount, bridge, busy: agent?.isBusy ?? false, confirmAllWrites },
    );
  /** The display of the device: dot, label, detail line. */
  const publishDevice = () => {
    const d = deviceState({
      nodeOk,
      hasKey: keys.source !== "missing",
      phase,
      bridge,
      updating,
      busy: agent?.isBusy ?? false,
      model: cfg.model,
      effort: cfg.effort,
      tools: toolCount,
      notice,
    });
    max.outlet("state", d.state);
    max.outlet("label", ...maxWords(d.label));
    max.outlet("status", ...maxWords(d.detail));
  };
  const publishState = () => {
    ui.broadcast(currentState());
    publishDevice();
  };
  const postError = (message: string) => {
    const m = redact(message, keys.secrets);
    log.error(m);
    max.post(`ClaudePanel error: ${m}`);
    ui.broadcast({ type: "error", message: m });
  };

  const uiEvents = {
    emit(ev: AgentEvent) {
      if (ev.type === "error") ev = { ...ev, message: redact(ev.message, keys.secrets) };
      ui.broadcast(ev);
      if (ev.type === "usage") max.outlet("cost", ev.costTurn ?? 0, ev.costSession ?? 0);
      if (ev.type === "error") {
        log.error(`ui error: ${ev.message}`);
        max.post(`ClaudePanel error: ${ev.message}`);
      }
    },
  };

  /** The replay after a reconnect: errors are redacted like the live event. */
  const historyItems = (): HistoryItem[] =>
    (agent?.history() ?? []).map((i) => (i.kind === "error" ? { ...i, message: redact(i.message, keys.secrets) } : i));

  // ------------------------------------------------------------------ API key
  const client = new SwappableClient((apiKey) => {
    const sdk = new Anthropic({ apiKey, maxRetries: 10 });
    // fallbacks / output_config are typed on the beta resource; headers and signal are request options.
    return {
      messages: {
        stream: (params, options) =>
          sdk.beta.messages.stream(params as unknown as Parameters<typeof sdk.beta.messages.stream>[0], options) as unknown as StreamLike,
      },
    };
  });
  /** Puts the key in use into the client (next request on) and shows its source. */
  const applyKey = () => {
    client.setKey(keys.apiKey);
    publishState();
  };
  const onKeyMessage = async (msg: Extract<UiMessage, { type: "key_set" | "key_clear" }>, ws: Parameters<typeof ui.send>[0]) => {
    const ev = await handleKeyMessage(keys, msg, { busy: agent?.isBusy ?? false });
    reloadOnSubmit = false;
    applyKey();
    ui.send(ws, ev);
    log.info(`${msg.type} ${ev.ok ? `ok source ${ev.keySource}` : `failed ${ev.error}`}`);
  };

  // ------------------------------------------------------------------ MCP + agent
  const launcherCfg = { httpPort: cfg.httpPort, root: cfg.root, uv: cfg.uv, spawn: cfg.spawn, tokenPath: cfg.tokenPath, logDir: cfg.logDir };
  const bridgeClient = new McpBridge({
    url: mcpUrl(cfg.httpPort),
    token: () => readToken(cfg.tokenPath),
    ensure: () => ensureMcpServer(launcherCfg, log),
    log,
  });

  let connecting: Promise<void> | null = null;
  const connect = (): Promise<void> => {
    if (connecting) return connecting;
    connecting = (async () => {
      phase = "connecting";
      publishState();
      try {
        const { spawned } = await ensureMcpServer(launcherCfg, log);
        const info = await bridgeClient.connect();
        log.info(`mcp ready (${spawned ? "spawned" : "existing"} server): ${info.tools.length} tools`);
        toolCount = info.tools.length;
        try {
          const st = await bridgeClient.callTool("bridge_status", {}, 5000);
          bridge = st.isError ? "down" : "ok";
          if (st.isError) postError("Live에 연결되지 않았습니다. Live 설정 > Link, Tempo & MIDI에서 Control Surface ClaudeBridge를 선택하세요.");
        } catch (e) {
          bridge = "down";
          log.error(`bridge_status failed: ${errorMessage(e)}`);
        }
        if (!agent) {
          agent = new Agent({
            client,
            mcp: bridgeClient,
            ui: uiEvents,
            cfg: { model: cfg.model, effort: cfg.effort, maxIter: cfg.maxIter, compactAt: cfg.compactAt, fallbacks: cfg.fallbacks },
            tools: info.tools,
            instructions: info.instructions,
            log,
            hooks: {
              onBusy: (busy) => {
                publishState();
                if (!busy && clearedPending) sendCleared();
              },
              onBridge: (ok) => {
                if ((ok ? "ok" : "down") !== bridge) {
                  bridge = ok ? "ok" : "down";
                  publishState();
                }
              },
              onNotice: (text) => {
                notice = text;
                publishState();
              },
              onAuthError: () => {
                reloadOnSubmit = true;
              },
            },
          });
          agent.confirmAllWrites = confirmAllWrites;
        }
        phase = "ready";
        notice = "";
      } catch (e) {
        phase = "down";
        postError(errorMessage(e));
      } finally {
        connecting = null;
        publishState();
      }
    })();
    return connecting;
  };

  const sendCleared = () => {
    clearedPending = false;
    ui.broadcast({ type: "history", items: historyItems() });
    ui.broadcast(agent?.usageEvent() ?? { type: "usage", turn: null, session: null, costTurn: 0, costSession: 0 });
    max.outlet("cost", 0, 0);
  };

  const newChat = () => {
    if (!agent) return sendCleared();
    agent.reset();
    if (agent.isBusy) clearedPending = true;
    else sendCleared();
  };

  const refuseWhileUpdating = () => ui.broadcast({ type: "error", message: UPDATING });

  const submit = async (text: string, images?: ImageInput[], mode: SubmitMode = "queue") => {
    if (updating) return refuseWhileUpdating();
    if (agent?.isBusy) return agent.submit(text, images, mode);
    if (!keys.apiKey || reloadOnSubmit) {
      // The key may have been added or fixed in the terminal or the env file.
      reloadOnSubmit = false;
      await keys.reload();
      applyKey();
    }
    if (!keys.apiKey) {
      ui.broadcast({ type: "error", message: NO_KEY });
      return;
    }
    if (!nodeOk) {
      ui.broadcast({ type: "error", message: `node.script의 Node ${process.version}는 지원하지 않습니다(18 이상 필요).` });
      return;
    }
    if (!agent || !bridgeClient.connected) await connect();
    if (!agent) return; // connect() already reported why
    if (updating) return refuseWhileUpdating(); // the button was pressed while this message was waiting above
    await agent.submit(text, images, mode);
  };

  // ------------------------------------------------------------------ UI wiring
  ui.onConnect((ws) => {
    ui.send(ws, currentState());
    ui.send(ws, { type: "history", items: historyItems() });
    if (updateView) ui.send(ws, updateView);
    if (agent) {
      ui.send(ws, agent.usageEvent());
      ui.send(ws, agent.queueEvent());
    }
  });
  ui.onMessage((msg, ws) => {
    switch (msg.type) {
      case "user":
        submit(msg.text, msg.images, msg.mode ?? "queue").catch((e) => postError(errorMessage(e)));
        break;
      case "queue_now":
        agent?.sendNow(msg.id);
        break;
      case "queue_cancel":
        agent?.cancelQueued(msg.id);
        break;
      case "confirm":
        agent?.confirm(msg.id, msg.ok);
        break;
      case "abort":
        agent?.abort();
        break;
      case "new":
        newChat();
        break;
      case "settings":
        confirmAllWrites = msg.confirmAllWrites;
        if (agent) agent.confirmAllWrites = confirmAllWrites;
        publishState();
        break;
      case "key_set":
      case "key_clear":
        onKeyMessage(msg, ws).catch((e) => postError(errorMessage(e)));
        break;
    }
  });

  // ------------------------------------------------------------------ update (docs/design/panel-update.md)
  const showUpdate = (view: Omit<UpdateEvent, "type">) => {
    updateView = { type: "update", ...view };
    ui.broadcast(updateView);
  };
  /** Fixed English words and a 7-digit commit only: commit titles and file names go to the chat window. */
  const deviceLine = (text: string) => {
    max.outlet("update", ...maxWords(text));
    max.post(`ClaudePanel update: ${text}`);
  };
  const wait = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));
  const serverHealth = async () => {
    try {
      return await checkHealth(cfg.httpPort, readToken(cfg.tokenPath));
    } catch {
      return "down"; // no token: nothing of ours can be running
    }
  };
  /** killActive() in shutdown() ends the running command; this keeps the next one from starting. */
  const runUnlessClosing: Run = async (file, args, opts) =>
    closing ? { code: null, stdout: "", stderr: "the agent is closing", timedOut: false } : spawnRun(file, args, opts);

  /** S9: hand the report over, end our MCP server, ask the patch to stop and start this script. */
  const restart = async (o: Extract<Outcome, { kind: "ready" }>) => {
    writeHandoff(cfg.confDir, {
      v: 1,
      at: new Date().toISOString(),
      oldBuild: __BUILD__,
      commit: o.to,
      device: o.device,
      lines: o.lines,
    });
    showUpdate({ running: true, restarting: true, lines: [RESTARTING] });
    // A connect that is still running could start the server again after it was stopped.
    if (connecting) await connecting;
    // The new agent must not find the old server while it is ending: it would attach and lose it.
    const ours = spawnedServerAlive();
    await Promise.race([bridgeClient.close(), wait(2000)]); // the same limit as in shutdown()
    stopSpawnedServer();
    for (const end = Date.now() + 3000; ours && Date.now() < end && (await serverHealth()) !== "down"; ) await wait(250);
    log.info("update restarting");
    fastExit = true;
    deviceLine(RESTARTING_DEVICE);
    max.outlet("restart");
    await wait(10_000);
    // Still here: the patch did not stop us. The next message connects (and starts the server) again.
    fastExit = false;
    log.error("update restart: still running after 10 s");
    deviceLine(failedDevice("restart"));
    showUpdate({ running: false, restarting: false, lines: [RESTART_FAILED] });
  };

  const update = async () => {
    if (updating) return;
    updating = true;
    publishDevice();
    try {
      const home = homedir();
      const tools = findTools(cfg, home, process.execPath);
      const o = await runUpdate({
        root: cfg.root,
        bundlePath: __filename,
        runningBuild: __BUILD__,
        home,
        tools,
        env: childEnv(home, tools, cfg.uv, process.env),
        run: runUnlessClosing,
        busy: () => agent?.isBusy ?? false,
        foreignServer: async () => !spawnedServerAlive() && (await serverHealth()) === "ok",
        progress: (step) => {
          deviceLine(PHASE_DEVICE[step]);
          showUpdate({ running: true, restarting: false, lines: [PHASE_TEXT[step]] });
        },
        log,
        secrets: keys.secrets,
      });
      if (closing) return;
      if (o.kind === "ready" && o.restart && !stub) return await restart(o);
      deviceLine(o.device);
      const lines = o.kind === "ready" && o.restart ? [...o.lines, RERUN_DEV] : o.lines;
      showUpdate({ running: false, restarting: false, lines });
    } catch (e) {
      // runUpdate does not throw: this is the restart (the report could not be written, ...).
      fastExit = false;
      log.error(`update failed: ${errorMessage(e)}`);
      deviceLine(failedDevice("restart"));
      showUpdate({ running: false, restarting: false, lines: [RESTART_FAILED] });
    } finally {
      updating = false;
      if (!closing) publishDevice();
    }
  };

  // ------------------------------------------------------------------ Max wiring
  max.addHandler("new", () => newChat());
  max.addHandler("abort", () => agent?.abort());
  max.addHandler("update", () => void update()); // the only way an update starts; arguments are ignored
  max.addHandler("browser", () => {
    execFile("/usr/bin/open", [ui.url], (err) => {
      if (err) postError(`open failed: ${errorMessage(err)}`);
    });
  });

  // ------------------------------------------------------------------ shutdown
  const shutdown = async (why: string) => {
    if (closing) return;
    closing = true;
    log.info(`shutdown (${why})`);
    killActive(); // npm or install.sh of an update must not outlive the device
    if (fastExit) process.exit(0);
    agent?.abort();
    try {
      await Promise.race([Promise.all([ui.close(), bridgeClient.close()]), new Promise((r) => setTimeout(r, 2000))]);
    } catch {
      /* ignore */
    }
    stopSpawnedServer();
    process.exit(0);
  };
  process.on("SIGINT", () => void shutdown("SIGINT"));
  process.on("SIGTERM", () => void shutdown("SIGTERM"));
  process.on("unhandledRejection", (e) => log.error(`unhandled rejection: ${errorMessage(e)}`));

  const handoff = readHandoff(cfg.confDir, __BUILD__, new Date());
  if (handoff) {
    updateView = { type: "update", running: false, restarting: false, lines: handoff.lines };
    log.info(`update handoff: ${handoff.device}`);
    deviceLine(handoff.device);
  } else {
    max.outlet("update", "Version", __COMMIT__.slice(0, 7));
  }
  max.outlet("url", url);
  if (stub) console.log(`ClaudePanel UI: ${url}`);
  applyKey();
  if (!keys.apiKey) postError(NO_KEY);
  await connect();
}

main().catch((e) => {
  const msg = redact(errorMessage(e));
  try {
    loadMaxApi().api.post(`ClaudePanel fatal: ${msg}`);
  } catch {
    /* ignore */
  }
  console.error(`ClaudePanel fatal: ${msg}`);
  process.exitCode = 1;
});
