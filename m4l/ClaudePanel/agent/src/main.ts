// node.script entry point of the Claude Panel device (docs/design/phase-5.md 4).
// Inside Max: `node.script agent.js`. Outside Max: `node dist/agent.js` (max-api is stubbed).
import Anthropic from "@anthropic-ai/sdk";
import { execFile } from "node:child_process";
import html from "../../ui/index.html";
import { Agent, type AgentEvent, type AnthropicLike, type ImageInput, type StreamLike, type SubmitMode } from "./agent";
import { Clipboard } from "./clipboard";
import { describeConfig, KEY_HELP, loadConfig } from "./config";
import { errorMessage, FileLogger, redact, type Logger } from "./log";
import { McpBridge } from "./mcp";
import { ensureMcpServer, mcpUrl, readToken, stopSpawnedServer } from "./serverLauncher";
import { stateEvent } from "./state";
import { HttpUi } from "./ui";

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

/** Max treats commas, semicolons and `$` as syntax: keep status words plain. */
function maxWords(text: string): string[] {
  return text
    .replace(/[,;$\\{}"]/g, " ")
    .split(/\s+/)
    .filter(Boolean);
}

async function main(): Promise<void> {
  const { api: max, stub } = loadMaxApi();
  max.post(`ClaudePanel node ${process.version}`);

  const cfg = await loadConfig({ bundleDir: __dirname });
  const log: Logger = new FileLogger(cfg.logDir, [cfg.apiKey], stub ? (line) => process.stderr.write(line + "\n") : null);
  log.info(`start build ${__BUILD__} node ${process.version} ${describeConfig(cfg)}${stub ? " (max-api stub)" : ""}`);

  const nodeMajor = Number.parseInt(process.versions.node, 10);
  const nodeOk = nodeMajor >= 18 && typeof fetch === "function";

  // ------------------------------------------------------------------ state
  let mcpPart = "connecting";
  let toolCount = 0;
  let bridge: "ok" | "down" = "down";
  let confirmAllWrites = false;
  let agent: Agent | null = null;
  let clearedPending = false;

  const ui = new HttpUi({ html, log, clipboard: new Clipboard() });
  const { url } = await ui.start();

  const statusText = () => `${mcpPart} ${cfg.model} ${cfg.effort} key ${cfg.keySource}${nodeOk ? "" : " node too old"}`;
  const currentState = () =>
    stateEvent(cfg, { status: statusText(), tools: toolCount, bridge, busy: agent?.isBusy ?? false, confirmAllWrites });
  const publishState = () => {
    const st = currentState();
    ui.broadcast(st);
    max.outlet("status", ...maxWords(st.status));
  };
  const postError = (message: string) => {
    const m = redact(message, [cfg.apiKey]);
    log.error(m);
    max.post(`ClaudePanel error: ${m}`);
    ui.broadcast({ type: "error", message: m });
  };

  const uiEvents = {
    emit(ev: AgentEvent) {
      ui.broadcast(ev);
      if (ev.type === "usage") max.outlet("cost", ev.costTurn ?? 0, ev.costSession ?? 0);
      if (ev.type === "error") {
        log.error(`ui error: ${ev.message}`);
        max.post(`ClaudePanel error: ${redact(ev.message, [cfg.apiKey])}`);
      }
    },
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
      mcpPart = "connecting";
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
        if (!agent && cfg.apiKey) {
          const sdk = new Anthropic({ apiKey: cfg.apiKey, maxRetries: 10 });
          // fallbacks / output_config are typed on the beta resource; headers and signal are request options.
          const client: AnthropicLike = {
            messages: {
              stream: (params, options) =>
                sdk.beta.messages.stream(params as unknown as Parameters<typeof sdk.beta.messages.stream>[0], options) as unknown as StreamLike,
            },
          };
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
                mcpPart = `ready ${toolCount} tools ${text}`;
                publishState();
              },
            },
          });
          agent.confirmAllWrites = confirmAllWrites;
        }
        mcpPart = `ready ${toolCount} tools`;
      } catch (e) {
        mcpPart = "mcp down";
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
    ui.broadcast({ type: "history", items: agent?.history() ?? [] });
    ui.broadcast(agent?.usageEvent() ?? { type: "usage", turn: null, session: null, costTurn: 0, costSession: 0 });
    max.outlet("cost", 0, 0);
  };

  const newChat = () => {
    if (!agent) return sendCleared();
    agent.reset();
    if (agent.isBusy) clearedPending = true;
    else sendCleared();
  };

  const submit = async (text: string, images?: ImageInput[], mode: SubmitMode = "queue") => {
    if (agent?.isBusy) return agent.submit(text, images, mode);
    if (!cfg.apiKey) {
      ui.broadcast({ type: "error", message: `API 키가 없습니다. 터미널에서 ${KEY_HELP} 로 등록한 뒤 장치를 다시 올리세요.` });
      return;
    }
    if (!nodeOk) {
      ui.broadcast({ type: "error", message: `node.script의 Node ${process.version}는 지원하지 않습니다(18 이상 필요).` });
      return;
    }
    if (!agent || !bridgeClient.connected) await connect();
    if (!agent) return; // connect() already reported why
    await agent.submit(text, images, mode);
  };

  // ------------------------------------------------------------------ UI wiring
  ui.onConnect((ws) => {
    ui.send(ws, currentState());
    ui.send(ws, { type: "history", items: agent?.history() ?? [] });
    if (agent) {
      ui.send(ws, agent.usageEvent());
      ui.send(ws, agent.queueEvent());
    }
  });
  ui.onMessage((msg) => {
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
    }
  });

  // ------------------------------------------------------------------ Max wiring
  max.addHandler("new", () => newChat());
  max.addHandler("abort", () => agent?.abort());
  max.addHandler("browser", () => {
    execFile("/usr/bin/open", [ui.url], (err) => {
      if (err) postError(`open failed: ${errorMessage(err)}`);
    });
  });

  // ------------------------------------------------------------------ shutdown
  let closing = false;
  const shutdown = async (why: string) => {
    if (closing) return;
    closing = true;
    log.info(`shutdown (${why})`);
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

  max.outlet("url", url);
  if (stub) console.log(`ClaudePanel UI: ${url}`);
  publishState();
  if (!cfg.apiKey) postError(`API 키가 없습니다. 터미널에서 ${KEY_HELP} 로 등록하세요.`);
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
