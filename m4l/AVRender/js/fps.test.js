// node --test m4l/AVRender/js/
const test = require("node:test");
const assert = require("node:assert/strict");

function fresh() {
	delete require.cache[require.resolve("./fps.js")];
	const f = require("./fps.js");
	const sent = [];
	let t = 1000;
	f._setSend((i, args) => sent.push([i].concat(args)));
	f._setNow(() => t);
	return { f, sent, advance: (ms) => { t += ms; } };
}

test("stats reports frame rate and worst interval", () => {
	const { f } = fresh();
	assert.equal(f.stats([0]), null);
	const s = f.stats([0, 16, 33, 50, 100]);
	assert.equal(s.worst, 50);
	assert.equal(s.fps.toFixed(1), "40.0");
});

test("a steady 60 fps stream reports ~60 every 500 ms, in the window and the device view", () => {
	const { f, sent, advance } = fresh();
	for (let i = 0; i < 90; i++) {
		f.bang();
		advance(1000 / 60);
	}
	const view = sent.filter((m) => m[0] === 1);
	const overlay = sent.filter((m) => m[0] === 0);
	assert.ok(view.length >= 2);
	assert.equal(view.length, overlay.length);
	assert.match(view[view.length - 1][2], /^fps (59|60)\.\d {2}worst 1[67](\.\d+)? ms$/);
});
