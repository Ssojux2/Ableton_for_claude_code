// node --test m4l/AVSend/js/
const test = require("node:test");
const assert = require("node:assert/strict");

function fresh(path, name) {
	delete require.cache[require.resolve("./send.js")];
	const s = require("./send.js");
	const sent = [];
	const api = { path, get: () => [name] };
	s._setSend((i, args) => sent.push([i].concat(args)));
	s._setApi(() => api);
	return { s, sent, api };
}

test("trackIndex reads normal tracks only", () => {
	const { s } = fresh();
	assert.equal(s.trackIndex('"live_set tracks 3"'), 3);
	assert.equal(s.trackIndex("live_set tracks 12"), 12);
	assert.equal(s.trackIndex('"live_set return_tracks 0"'), null);
	assert.equal(s.trackIndex('"live_set master_track"'), null);
	assert.equal(s.trackIndex(""), null);
});

test("nothing is sent before init", () => {
	const { s, sent } = fresh('"live_set tracks 0"', "Drums");
	s.slot(0);
	assert.deepEqual(sent, []);
});

test("Auto uses the track index and name", () => {
	const { s, sent } = fresh('"live_set tracks 2"', "Bass");
	s.slot(0);
	s.init();
	assert.deepEqual(sent, [[0, 2], [1, "set", "slot 3  Bass"]]);
	sent.length = 0;
	s.refresh();
	assert.deepEqual(sent, []);  // unchanged: nothing re-sent
});

test("Auto follows a track move on refresh", () => {
	const { s, sent, api } = fresh('"live_set tracks 2"', "Bass");
	s.init();
	sent.length = 0;
	api.path = '"live_set tracks 5"';
	s.refresh();
	assert.deepEqual(sent, [[0, 5], [1, "set", "slot 6  Bass"]]);
});

test("a manual slot wins over Auto", () => {
	const { s, sent } = fresh('"live_set tracks 2"', "Bass");
	s.init();
	sent.length = 0;
	s.slot(9);
	assert.deepEqual(sent, [[0, 8], [1, "set", "slot 9"]]);
});

test("return tracks, master and tracks past 16 write the unused row", () => {
	let { s, sent } = fresh('"live_set return_tracks 0"', "A-Reverb");
	s.init();
	assert.deepEqual(sent[0], [0, s.OFF_ROW]);
	assert.match(sent[1][2], /not a track/);
	({ s, sent } = fresh('"live_set tracks 16"', "Pad"));
	s.init();
	assert.deepEqual(sent, [[0, s.OFF_ROW], [1, "set", "track 17 > 16, set Slot"]]);
});
