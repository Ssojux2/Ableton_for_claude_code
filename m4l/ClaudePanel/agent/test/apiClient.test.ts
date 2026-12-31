import assert from "node:assert/strict";
import { test } from "node:test";
import { Agent, type RequestOptions, type RequestParams } from "../src/agent";
import { NO_KEY, SwappableClient } from "../src/apiClient";
import { assertHistoryValid, CFG, FakeClient, FakeMcp, FakeUi, HANG, msg, text, TOOLS, type Step } from "./helpers";

/** make() hands out one FakeClient per key. */
function setup(steps: Record<string, Step[]>) {
  const made: string[] = [];
  const clients: Record<string, FakeClient> = {};
  const client = new SwappableClient((key) => {
    made.push(key);
    return (clients[key] = new FakeClient(steps[key]));
  });
  const ui = new FakeUi();
  const agent = new Agent({ client, mcp: new FakeMcp(), ui, cfg: CFG, tools: TOOLS });
  return { made, clients, client, ui, agent };
}

const PARAMS = { messages: [] } as unknown as RequestParams;
const OPTIONS: RequestOptions = {};

test("SwappableClient: no key throws, one client per key change, null empties it", () => {
  const { client, made, clients } = setup({ a: [msg([text("A")], "end_turn")], b: [msg([text("B")], "end_turn")] });
  assert.throws(() => client.messages.stream(PARAMS, OPTIONS), { message: NO_KEY });
  client.setKey("a");
  client.setKey("a");
  assert.deepEqual(made, ["a"]);
  client.messages.stream(PARAMS, OPTIONS);
  client.setKey("b");
  client.messages.stream(PARAMS, OPTIONS);
  assert.deepEqual(made, ["a", "b"]);
  assert.equal(clients.a.calls.length, 1);
  assert.equal(clients.b.calls.length, 1);
  client.setKey(null);
  assert.throws(() => client.messages.stream(PARAMS, OPTIONS), { message: NO_KEY });
});

test("SwappableClient: a stream that has started finishes on the old client", async () => {
  const { client } = setup({ a: [msg([text("A")], "end_turn")], b: [HANG] });
  client.setKey("a");
  const stream = client.messages.stream(PARAMS, OPTIONS);
  client.setKey("b");
  assert.deepEqual((await stream.finalMessage()).content, [text("A")]);
});

test("Agent: starts without a key, works after setKey", async () => {
  const { client, clients, agent, ui } = setup({ a: [msg([text("ok")], "end_turn")] });
  client.setKey("a");
  await agent.run("템포 100");
  assert.equal(clients.a.calls.length, 1);
  assert.equal(ui.ofType("error").length, 0);
  assert.equal(agent.messages.length, 2);
});

test("Agent: a new key between turns keeps the conversation", async () => {
  const { client, clients, agent, ui } = setup({ a: [msg([text("first answer")], "end_turn")], b: [msg([text("second answer")], "end_turn")] });
  client.setKey("a");
  await agent.run("첫째");
  client.setKey("b");
  await agent.run("둘째");
  assert.equal(clients.a.calls.length, 1);
  const sent = clients.b.calls[0].params.messages;
  assert.equal(sent.length, 3);
  assert.equal(sent[0].content.at(-1)!.text, "첫째");
  assert.deepEqual(sent[1].content, [text("first answer")]);
  assert.equal(ui.ofType("error").length, 0);
  assertHistoryValid(clients.b, agent);
});
