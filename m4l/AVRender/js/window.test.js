// node --test m4l/AVRender/js/
const test = require("node:test");
const assert = require("node:assert/strict");

function fresh() {
	delete require.cache[require.resolve("./window.js")];
	const w = require("./window.js");
	const sent = [];
	w._setSend((i, args) => sent.push([i].concat(args)));
	return { w, sent };
}

test("displayRect accepts both orders of the last two values", () => {
	const { w } = fresh();
	assert.deepEqual(w.displayRect(0, 0, 1920, 1080), [0, 0, 1920, 1080]);
	assert.deepEqual(w.displayRect(0, 0, 1080, 1920), [0, 0, 1920, 1080]);
	assert.deepEqual(w.displayRect(1920, 0, 3840, 1080), [1920, 0, 3840, 1080]);
	assert.deepEqual(w.displayRect(-1920, 0, 1080, 0), [-1920, 0, 0, 1080]);
	assert.equal(w.displayRect(0, 0, 0, 0), null);
});

test("nothing moves before init", () => {
	const { w, sent } = fresh();
	w.display(1);
	w.fullscreen(1);
	assert.deepEqual(sent, []);
});

test("init places the window on the chosen display, then asks for fullscreen", () => {
	const { w, sent } = fresh();
	w.display(1);
	w.fullscreen(1);
	w.init();
	assert.deepEqual(sent.shift(), [1, "count"]);
	w.count(2);
	assert.deepEqual(sent.shift(), [1, "coords", 1]);
	w.coords(1, 1920, 0, 3840, 1080);
	assert.deepEqual(sent.shift(), [0, "fullscreen", 0]);
	assert.deepEqual(sent.shift(), [0, "rect", 1960, 40, 2920, 580]);
	assert.deepEqual(sent.shift(), [3, 1]);
	assert.deepEqual(sent.shift(), [2, "set", "display 2  1920x1080  fullscreen"]);
});

test("missing display falls back to Main and says so", () => {
	const { w, sent } = fresh();
	w.display(3);
	w.init();
	w.count(1);
	assert.deepEqual(sent[1], [1, "coords", 0]);
	w.coords(0, 0, 0, 1440, 900);
	assert.match(sent[sent.length - 1][2], /display 4 missing, using Main/);
});

test("fullscreen off exits without moving", () => {
	const { w, sent } = fresh();
	w.init();
	sent.length = 0;
	w.fullscreen(0);
	assert.deepEqual(sent[0], [0, "fullscreen", 0]);
	assert.equal(sent.length, 2);
});

test("small displays shrink the window to fit inside the margins", () => {
	const { w } = fresh();
	assert.deepEqual(w.windowRect([0, 0, 800, 600]), [40, 40, 760, 560]);
});
